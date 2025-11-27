from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.models import Order, OrderItem, MenuItem, Restaurant, Customer
from datetime import datetime, timedelta

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/place', methods=['POST'])
@jwt_required()
def place_order():
    """Place a new order"""
    try:
        current_customer_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['restaurant_id', 'items', 'delivery_address']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        if not data['items'] or not isinstance(data['items'], list):
            return jsonify({'error': 'Order must contain at least one item'}), 400
        
        # Verify restaurant exists and is active
        restaurant = Restaurant.query.filter_by(id=data['restaurant_id'], is_active=True).first()
        if not restaurant:
            return jsonify({'error': 'Restaurant not found or not available'}), 404
        
        # Calculate order totals
        total_amount = 0
        order_items_data = []
        
        for item_data in data['items']:
            if 'menu_item_id' not in item_data or 'quantity' not in item_data:
                return jsonify({'error': 'Each item must have menu_item_id and quantity'}), 400
            
            quantity = item_data['quantity']
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be greater than 0'}), 400
            
            # Verify menu item exists and belongs to restaurant
            menu_item = MenuItem.query.filter_by(
                id=item_data['menu_item_id'],
                restaurant_id=data['restaurant_id'],
                available=True
            ).first()
            
            if not menu_item:
                return jsonify({'error': f'Menu item {item_data["menu_item_id"]} not found or not available'}), 404
            
            item_total = menu_item.price * quantity
            total_amount += item_total
            
            order_items_data.append({
                'menu_item_id': menu_item.id,
                'quantity': quantity,
                'unit_price': menu_item.price,
                'total_price': item_total,
                'special_instructions': item_data.get('special_instructions', '')
            })
        
        # Check minimum order requirement
        if total_amount < restaurant.minimum_order:
            return jsonify({
                'error': f'Minimum order amount is ${restaurant.minimum_order:.2f}. Current total: ${total_amount:.2f}'
            }), 400
        
        # Calculate additional costs
        delivery_fee = restaurant.delivery_fee
        tax_rate = 0.08  # 8% tax
        tax_amount = total_amount * tax_rate
        discount_amount = data.get('discount_amount', 0.0)
        final_amount = total_amount + delivery_fee + tax_amount - discount_amount
        
        # Calculate estimated delivery time
        estimated_delivery = datetime.utcnow() + timedelta(minutes=restaurant.delivery_time)
        
        # Create order
        order = Order(
            customer_id=current_customer_id,
            restaurant_id=data['restaurant_id'],
            total_amount=total_amount,
            delivery_fee=delivery_fee,
            tax_amount=tax_amount,
            discount_amount=discount_amount,
            final_amount=final_amount,
            payment_method=data.get('payment_method', 'cash'),
            delivery_address=data['delivery_address'],
            delivery_instructions=data.get('delivery_instructions', ''),
            estimated_delivery_time=estimated_delivery
        )
        
        db.session.add(order)
        db.session.flush()  # Get order ID
        
        # Create order items
        for item_data in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                **item_data
            )
            db.session.add(order_item)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Order placed successfully',
            'order': order.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to place order', 'details': str(e)}), 500

@orders_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    """Get a specific order by ID"""
    try:
        current_customer_id = get_jwt_identity()
        
        order = Order.query.filter_by(id=order_id, customer_id=current_customer_id).first()
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        return jsonify({'order': order.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get order', 'details': str(e)}), 500

@orders_bp.route('/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_order_status(order_id):
    """Update order status (for demo purposes - normally restricted to restaurant/admin)"""
    try:
        current_customer_id = get_jwt_identity()
        data = request.get_json()
        
        if 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        allowed_statuses = ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled']
        if data['status'] not in allowed_statuses:
            return jsonify({'error': f'Invalid status. Allowed: {allowed_statuses}'}), 400
        
        order = Order.query.filter_by(id=order_id, customer_id=current_customer_id).first()
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Update status
        old_status = order.status
        order.status = data['status']
        
        # Update delivery time if delivered
        if data['status'] == 'delivered' and not order.actual_delivery_time:
            order.actual_delivery_time = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': f'Order status updated from {old_status} to {data["status"]}',
            'order': order.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update order status', 'details': str(e)}), 500

@orders_bp.route('/<int:order_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_order(order_id):
    """Cancel an order"""
    try:
        current_customer_id = get_jwt_identity()
        
        order = Order.query.filter_by(id=order_id, customer_id=current_customer_id).first()
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Check if order can be cancelled
        if order.status in ['delivered', 'cancelled']:
            return jsonify({'error': f'Cannot cancel order with status: {order.status}'}), 400
        
        if order.status == 'out_for_delivery':
            return jsonify({'error': 'Cannot cancel order that is out for delivery'}), 400
        
        # Cancel order
        order.status = 'cancelled'
        db.session.commit()
        
        return jsonify({
            'message': 'Order cancelled successfully',
            'order': order.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to cancel order', 'details': str(e)}), 500

@orders_bp.route('/active', methods=['GET'])
@jwt_required()
def get_active_orders():
    """Get customer's active orders (not delivered or cancelled)"""
    try:
        current_customer_id = get_jwt_identity()
        
        active_orders = Order.query.filter(
            Order.customer_id == current_customer_id,
            Order.status.notin_(['delivered', 'cancelled'])
        ).order_by(Order.created_at.desc()).all()
        
        return jsonify({
            'active_orders': [order.to_dict() for order in active_orders],
            'count': len(active_orders)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get active orders', 'details': str(e)}), 500

@orders_bp.route('/calculate', methods=['POST'])
@jwt_required()
def calculate_order_total():
    """Calculate order total without placing the order"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'restaurant_id' not in data or 'items' not in data:
            return jsonify({'error': 'restaurant_id and items are required'}), 400
        
        # Verify restaurant exists
        restaurant = Restaurant.query.filter_by(id=data['restaurant_id'], is_active=True).first()
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        # Calculate totals
        total_amount = 0
        items_summary = []
        
        for item_data in data['items']:
            if 'menu_item_id' not in item_data or 'quantity' not in item_data:
                return jsonify({'error': 'Each item must have menu_item_id and quantity'}), 400
            
            quantity = item_data['quantity']
            if quantity <= 0:
                continue
            
            menu_item = MenuItem.query.filter_by(
                id=item_data['menu_item_id'],
                restaurant_id=data['restaurant_id'],
                available=True
            ).first()
            
            if menu_item:
                item_total = menu_item.price * quantity
                total_amount += item_total
                
                items_summary.append({
                    'name': menu_item.name,
                    'quantity': quantity,
                    'unit_price': menu_item.price,
                    'total_price': item_total
                })
        
        # Calculate additional costs
        delivery_fee = restaurant.delivery_fee
        tax_rate = 0.08
        tax_amount = total_amount * tax_rate
        discount_amount = data.get('discount_amount', 0.0)
        final_amount = total_amount + delivery_fee + tax_amount - discount_amount
        
        return jsonify({
            'restaurant': restaurant.to_dict(),
            'items': items_summary,
            'calculation': {
                'subtotal': round(total_amount, 2),
                'delivery_fee': round(delivery_fee, 2),
                'tax_amount': round(tax_amount, 2),
                'discount_amount': round(discount_amount, 2),
                'final_amount': round(final_amount, 2)
            },
            'meets_minimum': total_amount >= restaurant.minimum_order
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to calculate order', 'details': str(e)}), 500

@orders_bp.route('/track/<int:order_id>', methods=['GET'])
@jwt_required()
def track_order(order_id):
    """Track order status and estimated delivery time"""
    try:
        current_customer_id = get_jwt_identity()
        
        order = Order.query.filter_by(id=order_id, customer_id=current_customer_id).first()
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        # Calculate progress percentage based on status
        status_progress = {
            'pending': 10,
            'confirmed': 25,
            'preparing': 50,
            'out_for_delivery': 75,
            'delivered': 100,
            'cancelled': 0
        }
        
        progress = status_progress.get(order.status, 0)
        
        # Estimate remaining time
        remaining_time = None
        if order.status in ['confirmed', 'preparing', 'out_for_delivery'] and order.estimated_delivery_time:
            remaining_minutes = (order.estimated_delivery_time - datetime.utcnow()).total_seconds() / 60
            if remaining_minutes > 0:
                remaining_time = max(1, int(remaining_minutes))  # At least 1 minute
        
        return jsonify({
            'order': order.to_dict(),
            'tracking': {
                'status': order.status,
                'progress_percentage': progress,
                'estimated_delivery_time': order.estimated_delivery_time.isoformat() if order.estimated_delivery_time else None,
                'remaining_minutes': remaining_time,
                'is_delivered': order.status == 'delivered',
                'is_cancelled': order.status == 'cancelled'
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to track order', 'details': str(e)}), 500