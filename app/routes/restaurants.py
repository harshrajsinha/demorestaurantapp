from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.models import Restaurant, MenuItem

restaurants_bp = Blueprint('restaurants', __name__)

@restaurants_bp.route('/', methods=['GET'])
def get_restaurants():
    """Get all active restaurants with optional filtering"""
    try:
        # Query parameters for filtering
        cuisine_type = request.args.get('cuisine_type')
        city = request.args.get('city')
        min_rating = request.args.get('min_rating', type=float)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # Build query
        query = Restaurant.query.filter_by(is_active=True)
        
        if cuisine_type:
            query = query.filter(Restaurant.cuisine_type.ilike(f'%{cuisine_type}%'))
        
        if city:
            query = query.filter(Restaurant.address.ilike(f'%{city}%'))
        
        if min_rating:
            query = query.filter(Restaurant.rating >= min_rating)
        
        # Order by rating (highest first)
        query = query.order_by(Restaurant.rating.desc())
        
        # Paginate
        restaurants = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'restaurants': [restaurant.to_dict() for restaurant in restaurants.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': restaurants.total,
                'pages': restaurants.pages,
                'has_prev': restaurants.has_prev,
                'has_next': restaurants.has_next
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get restaurants', 'details': str(e)}), 500

@restaurants_bp.route('/<int:restaurant_id>', methods=['GET'])
def get_restaurant(restaurant_id):
    """Get a specific restaurant by ID"""
    try:
        restaurant = Restaurant.query.filter_by(id=restaurant_id, is_active=True).first()
        
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        return jsonify({'restaurant': restaurant.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get restaurant', 'details': str(e)}), 500

@restaurants_bp.route('/<int:restaurant_id>/menu', methods=['GET'])
def get_restaurant_menu(restaurant_id):
    """Get menu items for a specific restaurant"""
    try:
        # Verify restaurant exists and is active
        restaurant = Restaurant.query.filter_by(id=restaurant_id, is_active=True).first()
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        # Query parameters for filtering
        category = request.args.get('category')
        available_only = request.args.get('available_only', 'true').lower() == 'true'
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)
        
        # Build query
        query = MenuItem.query.filter_by(restaurant_id=restaurant_id)
        
        if available_only:
            query = query.filter_by(available=True)
        
        if category:
            query = query.filter(MenuItem.category.ilike(f'%{category}%'))
        
        if min_price:
            query = query.filter(MenuItem.price >= min_price)
        
        if max_price:
            query = query.filter(MenuItem.price <= max_price)
        
        # Order by category, then by name
        menu_items = query.order_by(MenuItem.category, MenuItem.name).all()
        
        # Group by category
        categories = {}
        for item in menu_items:
            category_name = item.category or 'Other'
            if category_name not in categories:
                categories[category_name] = []
            categories[category_name].append(item.to_dict())
        
        return jsonify({
            'restaurant': restaurant.to_dict(),
            'menu': {
                'categories': categories,
                'total_items': len(menu_items)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get menu', 'details': str(e)}), 500

@restaurants_bp.route('/<int:restaurant_id>/menu/<int:item_id>', methods=['GET'])
def get_menu_item(restaurant_id, item_id):
    """Get a specific menu item"""
    try:
        menu_item = MenuItem.query.filter_by(
            id=item_id, 
            restaurant_id=restaurant_id
        ).first()
        
        if not menu_item:
            return jsonify({'error': 'Menu item not found'}), 404
        
        return jsonify({'menu_item': menu_item.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get menu item', 'details': str(e)}), 500

@restaurants_bp.route('/search', methods=['GET'])
def search_restaurants():
    """Search restaurants by name, cuisine, or description"""
    try:
        query_text = request.args.get('q', '').strip()
        if not query_text:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Search in name, description, and cuisine_type
        search_filter = db.or_(
            Restaurant.name.ilike(f'%{query_text}%'),
            Restaurant.description.ilike(f'%{query_text}%'),
            Restaurant.cuisine_type.ilike(f'%{query_text}%')
        )
        
        restaurants = Restaurant.query.filter(
            Restaurant.is_active == True,
            search_filter
        ).order_by(Restaurant.rating.desc()).limit(20).all()
        
        return jsonify({
            'query': query_text,
            'restaurants': [restaurant.to_dict() for restaurant in restaurants],
            'count': len(restaurants)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Search failed', 'details': str(e)}), 500

@restaurants_bp.route('/menu/search', methods=['GET'])
def search_menu_items():
    """Search menu items across all restaurants"""
    try:
        query_text = request.args.get('q', '').strip()
        if not query_text:
            return jsonify({'error': 'Search query is required'}), 400
        
        restaurant_id = request.args.get('restaurant_id', type=int)
        category = request.args.get('category')
        max_price = request.args.get('max_price', type=float)
        
        # Build search query
        search_filter = db.or_(
            MenuItem.name.ilike(f'%{query_text}%'),
            MenuItem.description.ilike(f'%{query_text}%')
        )
        
        query = MenuItem.query.join(Restaurant).filter(
            Restaurant.is_active == True,
            MenuItem.available == True,
            search_filter
        )
        
        if restaurant_id:
            query = query.filter(MenuItem.restaurant_id == restaurant_id)
        
        if category:
            query = query.filter(MenuItem.category.ilike(f'%{category}%'))
        
        if max_price:
            query = query.filter(MenuItem.price <= max_price)
        
        menu_items = query.order_by(MenuItem.price).limit(50).all()
        
        # Include restaurant info with each item
        results = []
        for item in menu_items:
            item_dict = item.to_dict()
            item_dict['restaurant'] = {
                'id': item.restaurant.id,
                'name': item.restaurant.name,
                'delivery_fee': item.restaurant.delivery_fee,
                'minimum_order': item.restaurant.minimum_order
            }
            results.append(item_dict)
        
        return jsonify({
            'query': query_text,
            'menu_items': results,
            'count': len(results)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Search failed', 'details': str(e)}), 500

@restaurants_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all available menu categories"""
    try:
        categories = db.session.query(MenuItem.category).filter(
            MenuItem.category.isnot(None),
            MenuItem.available == True
        ).distinct().all()
        
        category_list = [cat[0] for cat in categories if cat[0]]
        
        return jsonify({'categories': sorted(category_list)}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get categories', 'details': str(e)}), 500