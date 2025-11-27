from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash
from app import db
from app.models.models import Customer

customers_bp = Blueprint('customers', __name__)

@customers_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update customer profile"""
    try:
        current_customer_id = get_jwt_identity()
        data = request.get_json()
        
        customer = Customer.query.get(current_customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        # Update allowed fields
        allowed_fields = ['first_name', 'last_name', 'phone', 'address', 'city', 'postal_code']
        for field in allowed_fields:
            if field in data:
                setattr(customer, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'customer': customer.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update profile', 'details': str(e)}), 500

@customers_bp.route('/deactivate', methods=['POST'])
@jwt_required()
def deactivate_account():
    """Deactivate customer account"""
    try:
        current_customer_id = get_jwt_identity()
        data = request.get_json()
        
        # Require password confirmation
        if 'password' not in data:
            return jsonify({'error': 'Password confirmation required'}), 400
        
        customer = Customer.query.get(current_customer_id)
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        # Verify password
        from werkzeug.security import check_password_hash
        if not check_password_hash(customer.password_hash, data['password']):
            return jsonify({'error': 'Invalid password'}), 401
        
        # Deactivate account
        customer.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'Account deactivated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to deactivate account', 'details': str(e)}), 500

@customers_bp.route('/order-history', methods=['GET'])
@jwt_required()
def get_order_history():
    """Get customer's order history"""
    try:
        current_customer_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')  # Optional status filter
        
        # Build query
        from app.models.models import Order
        query = Order.query.filter_by(customer_id=current_customer_id)
        
        if status:
            query = query.filter_by(status=status)
        
        # Order by creation date (newest first)
        query = query.order_by(Order.created_at.desc())
        
        # Paginate
        orders = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'orders': [order.to_dict() for order in orders.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': orders.total,
                'pages': orders.pages,
                'has_prev': orders.has_prev,
                'has_next': orders.has_next
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get order history', 'details': str(e)}), 500

@customers_bp.route('/addresses', methods=['GET'])
@jwt_required()
def get_saved_addresses():
    """Get customer's saved addresses (for future enhancement)"""
    try:
        current_customer_id = get_jwt_identity()
        customer = Customer.query.get(current_customer_id)
        
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        # For now, return the primary address
        # In a real app, you might have a separate Address model
        addresses = []
        if customer.address:
            addresses.append({
                'id': 1,
                'type': 'primary',
                'address': customer.address,
                'city': customer.city,
                'postal_code': customer.postal_code
            })
        
        return jsonify({'addresses': addresses}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get addresses', 'details': str(e)}), 500