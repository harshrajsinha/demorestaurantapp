from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import re

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant_orders.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)

# Models
class Customer(db.Model):
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(128), nullable=False)
    address = db.Column(db.Text, nullable=True)
    city = db.Column(db.String(50), nullable=True)
    postal_code = db.Column(db.String(10), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    orders = db.relationship('Order', backref='customer', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'postal_code': self.postal_code,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }

class Restaurant(db.Model):
    __tablename__ = 'restaurants'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    address = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    cuisine_type = db.Column(db.String(50), nullable=True)
    rating = db.Column(db.Float, default=0.0)
    delivery_fee = db.Column(db.Float, default=2.99)
    minimum_order = db.Column(db.Float, default=10.00)
    delivery_time = db.Column(db.Integer, default=30)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    menu_items = db.relationship('MenuItem', backref='restaurant', lazy=True, cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='restaurant', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'address': self.address,
            'phone': self.phone,
            'email': self.email,
            'cuisine_type': self.cuisine_type,
            'rating': self.rating,
            'delivery_fee': self.delivery_fee,
            'minimum_order': self.minimum_order,
            'delivery_time': self.delivery_time,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class MenuItem(db.Model):
    __tablename__ = 'menu_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=True)
    image_url = db.Column(db.String(200), nullable=True)
    available = db.Column(db.Boolean, default=True)
    preparation_time = db.Column(db.Integer, default=15)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    order_items = db.relationship('OrderItem', backref='menu_item', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'category': self.category,
            'image_url': self.image_url,
            'available': self.available,
            'preparation_time': self.preparation_time,
            'restaurant_id': self.restaurant_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey('restaurants.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    total_amount = db.Column(db.Float, nullable=False)
    delivery_fee = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    final_amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(20), default='cash')
    payment_status = db.Column(db.String(20), default='pending')
    delivery_address = db.Column(db.Text, nullable=False)
    delivery_instructions = db.Column(db.Text, nullable=True)
    estimated_delivery_time = db.Column(db.DateTime, nullable=True)
    actual_delivery_time = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    order_items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'restaurant_id': self.restaurant_id,
            'status': self.status,
            'total_amount': self.total_amount,
            'delivery_fee': self.delivery_fee,
            'tax_amount': self.tax_amount,
            'discount_amount': self.discount_amount,
            'final_amount': self.final_amount,
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'delivery_address': self.delivery_address,
            'delivery_instructions': self.delivery_instructions,
            'estimated_delivery_time': self.estimated_delivery_time.isoformat() if self.estimated_delivery_time else None,
            'actual_delivery_time': self.actual_delivery_time.isoformat() if self.actual_delivery_time else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'items': [item.to_dict() for item in self.order_items]
        }

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey('menu_items.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    special_instructions = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'menu_item_id': self.menu_item_id,
            'menu_item_name': self.menu_item.name if self.menu_item else None,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'special_instructions': self.special_instructions,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Helper functions
def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, "Password is valid"

# Routes
@app.route('/')
def index():
    """
    API Root Endpoint
    
    Description:
        Welcome endpoint that provides information about available API endpoints
        
    Returns:
        JSON response with welcome message and available endpoint URLs
        
    Response Format:
        {
            "message": "Welcome to Restaurant Order API",
            "endpoints": {
                "auth": "/api/auth",
                "customers": "/api/customers",
                "restaurants": "/api/restaurants", 
                "orders": "/api/orders"
            }
        }
    """
    return jsonify({
        'message': 'Welcome to Restaurant Order API',
        'endpoints': {
            'auth': '/api/auth',
            'customers': '/api/customers', 
            'restaurants': '/api/restaurants',
            'orders': '/api/orders'
        }
    })

@app.route('/api/health')
def health_check():
    """
    Health Check Endpoint
    
    Description:
        Check the health status of the API server
        
    Method: GET
    
    Authentication: Not required
    
    Response Codes:
        200: Server is healthy and operational
        
    Response Format:
        {
            "status": "healthy",
            "timestamp": "2025-11-02T10:30:00.000Z"
        }
    """
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow()})

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """
    Customer Registration Endpoint
    
    Description:
        Register a new customer account in the system
        
    Method: POST
    
    Authentication: Not required
    
    Request Body Parameters:
        first_name (string, required): Customer's first name (max 50 chars)
        last_name (string, required): Customer's last name (max 50 chars)
        email (string, required): Valid email address (max 120 chars, unique)
        password (string, required): Password (minimum 6 characters)
        phone (string, optional): Phone number (max 20 chars)
        address (string, optional): Street address
        city (string, optional): City name (max 50 chars)
        postal_code (string, optional): Postal/ZIP code (max 10 chars)
        
    Validation Rules:
        - Email must be valid format
        - Password must be at least 6 characters
        - Email must be unique (not already registered)
        
    Response Codes:
        201: Registration successful
        400: Invalid input data
        409: Email already exists
        500: Server error
        
    Success Response Format:
        {
            "message": "Customer registered successfully",
            "customer": { customer_object },
            "access_token": "jwt_token_string"
        }
        
    Error Response Format:
        {
            "error": "Error description"
        }
    """
    try:
        data = request.get_json()
        
        required_fields = ['first_name', 'last_name', 'email', 'password']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'{field} is required'}), 400
        
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400
        
        is_valid, message = validate_password(data['password'])
        if not is_valid:
            return jsonify({'error': message}), 400
        
        existing_customer = Customer.query.filter_by(email=data['email']).first()
        if existing_customer:
            return jsonify({'error': 'Customer with this email already exists'}), 409
        
        customer = Customer(
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data.get('phone'),
            password_hash=generate_password_hash(data['password']),
            address=data.get('address'),
            city=data.get('city'),
            postal_code=data.get('postal_code')
        )
        
        db.session.add(customer)
        db.session.commit()
        
        access_token = create_access_token(identity=customer.id)
        
        return jsonify({
            'message': 'Customer registered successfully',
            'customer': customer.to_dict(),
            'access_token': access_token
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """
    Customer Login Endpoint
    
    Description:
        Authenticate a customer and return access token
        
    Method: POST
    
    Authentication: Not required
    
    Request Body Parameters:
        email (string, required): Customer's registered email address
        password (string, required): Customer's password
        
    Validation Rules:
        - Email and password must be provided
        - Customer account must exist and be active
        - Password must match stored hash
        
    Response Codes:
        200: Login successful
        400: Missing email or password
        401: Invalid credentials or inactive account
        500: Server error
        
    Success Response Format:
        {
            "message": "Login successful",
            "customer": { customer_object },
            "access_token": "jwt_token_string"
        }
        
    Error Response Format:
        {
            "error": "Error description"
        }
        
    Notes:
        - JWT token expires in 24 hours
        - Token should be included in Authorization header for protected endpoints
    """
    try:
        data = request.get_json()
        
        if 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password are required'}), 400
        
        customer = Customer.query.filter_by(email=data['email']).first()
        
        if not customer or not customer.is_active:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        if not check_password_hash(customer.password_hash, data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        access_token = create_access_token(identity=customer.id)
        
        return jsonify({
            'message': 'Login successful',
            'customer': customer.to_dict(),
            'access_token': access_token
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Login failed', 'details': str(e)}), 500

@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """
    Get Customer Profile Endpoint
    
    Description:
        Retrieve the profile information of the currently authenticated customer
        
    Method: GET
    
    Authentication: Required (JWT token)
    
    Headers:
        Authorization (string, required): Bearer {jwt_token}
        
    Request Parameters: None
    
    Response Codes:
        200: Profile retrieved successfully
        401: Invalid or missing authentication token
        404: Customer not found
        500: Server error
        
    Success Response Format:
        {
            "customer": {
                "id": 1,
                "first_name": "John",
                "last_name": "Doe",
                "email": "john@example.com",
                "phone": "555-0123",
                "address": "123 Main St",
                "city": "Anytown",
                "postal_code": "12345",
                "is_active": true,
                "created_at": "2025-11-02T10:30:00.000Z"
            }
        }
        
    Error Response Format:
        {
            "error": "Error description"
        }
    """
    try:
        current_customer_id = get_jwt_identity()
        customer = Customer.query.get(current_customer_id)
        
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        return jsonify({'customer': customer.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get profile', 'details': str(e)}), 500

# Restaurant Routes
@app.route('/api/restaurants', methods=['GET'])
def get_restaurants():
    """
    Get All Restaurants Endpoint
    
    Description:
        Retrieve a paginated list of active restaurants
        
    Method: GET
    
    Authentication: Not required
    
    Query Parameters:
        page (integer, optional): Page number for pagination (default: 1)
        per_page (integer, optional): Number of restaurants per page (default: 20, max: 100)
        
    Validation Rules:
        - Only active restaurants are returned
        - Results are ordered by rating (highest first)
        
    Response Codes:
        200: Restaurants retrieved successfully
        500: Server error
        
    Success Response Format:
        {
            "restaurants": [
                {
                    "id": 1,
                    "name": "Pizza Palace",
                    "description": "Authentic Italian pizzas and pasta",
                    "address": "123 Main Street, City",
                    "phone": "555-0101",
                    "email": "info@pizzapalace.com",
                    "cuisine_type": "Italian",
                    "rating": 4.5,
                    "delivery_fee": 2.99,
                    "minimum_order": 10.00,
                    "delivery_time": 30,
                    "is_active": true,
                    "created_at": "2025-11-02T09:00:00.000Z"
                }
            ],
            "pagination": {
                "page": 1,
                "per_page": 20,
                "total": 2,
                "pages": 1
            }
        }
        
    Error Response Format:
        {
            "error": "Error description"
        }
    """
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        restaurants = Restaurant.query.filter_by(is_active=True).order_by(Restaurant.rating.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'restaurants': [restaurant.to_dict() for restaurant in restaurants.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': restaurants.total,
                'pages': restaurants.pages
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get restaurants', 'details': str(e)}), 500

@app.route('/api/restaurants/<int:restaurant_id>', methods=['GET'])
def get_restaurant(restaurant_id):
    """
    Get Restaurant Details Endpoint
    
    Description:
        Retrieve detailed information about a specific restaurant
        
    Method: GET
    
    Authentication: Not required
    
    Path Parameters:
        restaurant_id (integer, required): Unique identifier of the restaurant
        
    Validation Rules:
        - Restaurant must exist and be active
        
    Response Codes:
        200: Restaurant details retrieved successfully
        404: Restaurant not found or inactive
        500: Server error
        
    Success Response Format:
        {
            "restaurant": {
                "id": 1,
                "name": "Pizza Palace",
                "description": "Authentic Italian pizzas and pasta",
                "address": "123 Main Street, City",
                "phone": "555-0101",
                "email": "info@pizzapalace.com",
                "cuisine_type": "Italian",
                "rating": 4.5,
                "delivery_fee": 2.99,
                "minimum_order": 10.00,
                "delivery_time": 30,
                "is_active": true,
                "created_at": "2025-11-02T09:00:00.000Z"
            }
        }
        
    Error Response Format:
        {
            "error": "Restaurant not found"
        }
    """
    try:
        restaurant = Restaurant.query.filter_by(id=restaurant_id, is_active=True).first()
        
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        return jsonify({'restaurant': restaurant.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get restaurant', 'details': str(e)}), 500

@app.route('/api/restaurants/<int:restaurant_id>/menu', methods=['GET'])
def get_restaurant_menu(restaurant_id):
    """
    Get Restaurant Menu Endpoint
    
    Description:
        Retrieve the complete menu for a specific restaurant, organized by categories
        
    Method: GET
    
    Authentication: Not required
    
    Path Parameters:
        restaurant_id (integer, required): Unique identifier of the restaurant
        
    Validation Rules:
        - Restaurant must exist and be active
        - Only available menu items are returned
        - Items are organized by category and sorted by name
        
    Response Codes:
        200: Menu retrieved successfully
        404: Restaurant not found or inactive
        500: Server error
        
    Success Response Format:
        {
            "restaurant": { restaurant_object },
            "menu": {
                "categories": {
                    "Pizza": [
                        {
                            "id": 1,
                            "name": "Margherita Pizza",
                            "description": "Classic tomato and mozzarella",
                            "price": 12.99,
                            "category": "Pizza",
                            "image_url": null,
                            "available": true,
                            "preparation_time": 15,
                            "restaurant_id": 1,
                            "created_at": "2025-11-02T09:00:00.000Z"
                        }
                    ],
                    "Salad": [ ... ]
                },
                "total_items": 4
            }
        }
        
    Error Response Format:
        {
            "error": "Restaurant not found"
        }
        
    Notes:
        - Menu items are grouped by category
        - Items with no category are placed in "Other"
        - Only available items are included
    """
    try:
        restaurant = Restaurant.query.filter_by(id=restaurant_id, is_active=True).first()
        if not restaurant:
            return jsonify({'error': 'Restaurant not found'}), 404
        
        menu_items = MenuItem.query.filter_by(restaurant_id=restaurant_id, available=True).order_by(MenuItem.category, MenuItem.name).all()
        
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

# Order Routes
@app.route('/api/orders/place', methods=['POST'])
@jwt_required()
def place_order():
    """
    Place Order Endpoint
    
    Description:
        Create a new order for the authenticated customer
        
    Method: POST
    
    Authentication: Required (JWT token)
    
    Headers:
        Authorization (string, required): Bearer {jwt_token}
        Content-Type (string, required): application/json
        
    Request Body Parameters:
        restaurant_id (integer, required): ID of the restaurant to order from
        items (array, required): List of order items
            - menu_item_id (integer, required): ID of the menu item
            - quantity (integer, required): Quantity to order (must be > 0)
            - special_instructions (string, optional): Special preparation notes
        delivery_address (string, required): Complete delivery address
        delivery_instructions (string, optional): Instructions for delivery
        payment_method (string, optional): Payment method (default: "cash")
        discount_amount (float, optional): Discount amount to apply (default: 0.0)
        
    Validation Rules:
        - Restaurant must exist and be active
        - All menu items must exist, be available, and belong to the restaurant
        - Order total must meet restaurant's minimum order requirement
        - Quantities must be positive integers
        
    Calculations:
        - Tax rate: 8% of subtotal
        - Delivery fee: From restaurant settings
        - Final amount: subtotal + delivery_fee + tax - discount
        
    Response Codes:
        201: Order placed successfully
        400: Invalid input data or business rule violation
        401: Invalid or missing authentication token
        404: Restaurant or menu item not found
        500: Server error
        
    Success Response Format:
        {
            "message": "Order placed successfully",
            "order": {
                "id": 1,
                "customer_id": 1,
                "restaurant_id": 1,
                "status": "pending",
                "total_amount": 34.97,
                "delivery_fee": 2.99,
                "tax_amount": 2.80,
                "discount_amount": 0.00,
                "final_amount": 40.76,
                "payment_method": "card",
                "payment_status": "pending",
                "delivery_address": "123 Main St, Anytown",
                "delivery_instructions": "Ring doorbell",
                "estimated_delivery_time": "2025-11-02T11:00:00.000Z",
                "created_at": "2025-11-02T10:30:00.000Z",
                "items": [
                    {
                        "id": 1,
                        "menu_item_id": 1,
                        "menu_item_name": "Margherita Pizza",
                        "quantity": 2,
                        "unit_price": 12.99,
                        "total_price": 25.98,
                        "special_instructions": "Extra cheese"
                    }
                ]
            }
        }
        
    Error Response Format:
        {
            "error": "Error description"
        }
        
    Business Rules:
        - Minimum order requirement must be met
        - Estimated delivery time is calculated based on restaurant's delivery_time setting
        - Order status starts as "pending"
    """
    try:
        current_customer_id = get_jwt_identity()
        data = request.get_json()
        
        required_fields = ['restaurant_id', 'items', 'delivery_address']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        if not data['items'] or not isinstance(data['items'], list):
            return jsonify({'error': 'Order must contain at least one item'}), 400
        
        restaurant = Restaurant.query.filter_by(id=data['restaurant_id'], is_active=True).first()
        if not restaurant:
            return jsonify({'error': 'Restaurant not found or not available'}), 404
        
        total_amount = 0
        order_items_data = []
        
        for item_data in data['items']:
            if 'menu_item_id' not in item_data or 'quantity' not in item_data:
                return jsonify({'error': 'Each item must have menu_item_id and quantity'}), 400
            
            quantity = item_data['quantity']
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be greater than 0'}), 400
            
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
        
        if total_amount < restaurant.minimum_order:
            return jsonify({
                'error': f'Minimum order amount is ${restaurant.minimum_order:.2f}. Current total: ${total_amount:.2f}'
            }), 400
        
        delivery_fee = restaurant.delivery_fee
        tax_rate = 0.08
        tax_amount = total_amount * tax_rate
        discount_amount = data.get('discount_amount', 0.0)
        final_amount = total_amount + delivery_fee + tax_amount - discount_amount
        
        estimated_delivery = datetime.utcnow() + timedelta(minutes=restaurant.delivery_time)
        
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
        db.session.flush()
        
        for item_data in order_items_data:
            order_item = OrderItem(order_id=order.id, **item_data)
            db.session.add(order_item)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Order placed successfully',
            'order': order.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to place order', 'details': str(e)}), 500

@app.route('/api/orders/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    """
    Get Order Details Endpoint
    
    Description:
        Retrieve detailed information about a specific order for the authenticated customer
        
    Method: GET
    
    Authentication: Required (JWT token)
    
    Headers:
        Authorization (string, required): Bearer {jwt_token}
        
    Path Parameters:
        order_id (integer, required): Unique identifier of the order
        
    Security:
        - Customers can only access their own orders
        
    Response Codes:
        200: Order details retrieved successfully
        401: Invalid or missing authentication token
        404: Order not found or doesn't belong to customer
        500: Server error
        
    Success Response Format:
        {
            "order": {
                "id": 1,
                "customer_id": 1,
                "restaurant_id": 1,
                "status": "pending",
                "total_amount": 34.97,
                "delivery_fee": 2.99,
                "tax_amount": 2.80,
                "discount_amount": 0.00,
                "final_amount": 40.76,
                "payment_method": "card",
                "payment_status": "pending",
                "delivery_address": "123 Main St, Anytown",
                "delivery_instructions": "Ring doorbell",
                "estimated_delivery_time": "2025-11-02T11:00:00.000Z",
                "actual_delivery_time": null,
                "created_at": "2025-11-02T10:30:00.000Z",
                "updated_at": "2025-11-02T10:30:00.000Z",
                "items": [
                    {
                        "id": 1,
                        "order_id": 1,
                        "menu_item_id": 1,
                        "menu_item_name": "Margherita Pizza",
                        "quantity": 2,
                        "unit_price": 12.99,
                        "total_price": 25.98,
                        "special_instructions": "Extra cheese",
                        "created_at": "2025-11-02T10:30:00.000Z"
                    }
                ]
            }
        }
        
    Error Response Format:
        {
            "error": "Order not found"
        }
    """
    try:
        current_customer_id = get_jwt_identity()
        order = Order.query.filter_by(id=order_id, customer_id=current_customer_id).first()
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        return jsonify({'order': order.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get order', 'details': str(e)}), 500

@app.route('/api/orders/history', methods=['GET'])
@jwt_required()
def get_order_history():
    """
    Get Order History Endpoint
    
    Description:
        Retrieve paginated order history for the authenticated customer
        
    Method: GET
    
    Authentication: Required (JWT token)
    
    Headers:
        Authorization (string, required): Bearer {jwt_token}
        
    Query Parameters:
        page (integer, optional): Page number for pagination (default: 1)
        per_page (integer, optional): Number of orders per page (default: 10, max: 50)
        
    Ordering:
        - Orders are returned in reverse chronological order (newest first)
        
    Response Codes:
        200: Order history retrieved successfully
        401: Invalid or missing authentication token
        500: Server error
        
    Success Response Format:
        {
            "orders": [
                {
                    "id": 1,
                    "customer_id": 1,
                    "restaurant_id": 1,
                    "status": "delivered",
                    "total_amount": 34.97,
                    "final_amount": 40.76,
                    "payment_method": "card",
                    "delivery_address": "123 Main St, Anytown",
                    "estimated_delivery_time": "2025-11-02T11:00:00.000Z",
                    "actual_delivery_time": "2025-11-02T10:45:00.000Z",
                    "created_at": "2025-11-02T10:30:00.000Z",
                    "items": [ ... ]
                }
            ],
            "pagination": {
                "page": 1,
                "per_page": 10,
                "total": 5,
                "pages": 1
            }
        }
        
    Error Response Format:
        {
            "error": "Error description"
        }
        
    Security Notes:
        - Only returns orders belonging to the authenticated customer
    """
    try:
        current_customer_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        orders = Order.query.filter_by(customer_id=current_customer_id).order_by(Order.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'orders': [order.to_dict() for order in orders.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': orders.total,
                'pages': orders.pages
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get order history', 'details': str(e)}), 500

def create_sample_data():
    """Create sample restaurants and menu items for testing"""
    restaurant1 = Restaurant(
        name="Pizza Palace",
        description="Authentic Italian pizzas and pasta",
        address="123 Main Street, City",
        phone="555-0101",
        email="info@pizzapalace.com",
        cuisine_type="Italian",
        rating=4.5
    )
    
    restaurant2 = Restaurant(
        name="Burger Barn",
        description="Gourmet burgers and fries",
        address="456 Oak Avenue, City", 
        phone="555-0102",
        email="contact@burgerbarn.com",
        cuisine_type="American",
        rating=4.2
    )
    
    db.session.add(restaurant1)
    db.session.add(restaurant2)
    db.session.commit()
    
    menu_items = [
        MenuItem(name="Margherita Pizza", description="Classic tomato and mozzarella", price=12.99, category="Pizza", restaurant_id=restaurant1.id, available=True),
        MenuItem(name="Pepperoni Pizza", description="Pepperoni with mozzarella cheese", price=14.99, category="Pizza", restaurant_id=restaurant1.id, available=True),
        MenuItem(name="Caesar Salad", description="Fresh romaine with caesar dressing", price=8.99, category="Salad", restaurant_id=restaurant1.id, available=True),
        MenuItem(name="Spaghetti Carbonara", description="Classic pasta with bacon and cream", price=13.99, category="Pasta", restaurant_id=restaurant1.id, available=True),
        MenuItem(name="Classic Burger", description="Beef patty with lettuce, tomato, onion", price=9.99, category="Burger", restaurant_id=restaurant2.id, available=True),
        MenuItem(name="Cheese Burger", description="Classic burger with cheddar cheese", price=10.99, category="Burger", restaurant_id=restaurant2.id, available=True),
        MenuItem(name="Chicken Wings", description="Spicy buffalo wings", price=11.99, category="Appetizer", restaurant_id=restaurant2.id, available=True),
        MenuItem(name="French Fries", description="Crispy golden fries", price=4.99, category="Side", restaurant_id=restaurant2.id, available=True)
    ]
    
    for item in menu_items:
        db.session.add(item)
    
    db.session.commit()
    print("Sample data created successfully!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create sample data if database is empty
        if Restaurant.query.count() == 0:
            create_sample_data()
    
    app.run(debug=True, host='0.0.0.0', port=5000)