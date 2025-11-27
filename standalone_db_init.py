"""
Standalone database initialization script for Restaurant Order API
This creates the SQLite database and populates it with sample data
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

# Initialize Flask app for database operations
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant_orders.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)

# Define models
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

def create_customers():
    """Create 5 sample customers"""
    print("Creating customers...")
    
    customers_data = [
        {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@email.com',
            'password': 'password123',
            'phone': '555-0101',
            'address': '123 Main Street',
            'city': 'New York',
            'postal_code': '10001'
        },
        {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'email': 'jane.smith@email.com',
            'password': 'password123',
            'phone': '555-0102',
            'address': '456 Oak Avenue',
            'city': 'Los Angeles',
            'postal_code': '90210'
        },
        {
            'first_name': 'Michael',
            'last_name': 'Johnson',
            'email': 'michael.johnson@email.com',
            'password': 'password123',
            'phone': '555-0103',
            'address': '789 Pine Road',
            'city': 'Chicago',
            'postal_code': '60601'
        },
        {
            'first_name': 'Emily',
            'last_name': 'Davis',
            'email': 'emily.davis@email.com',
            'password': 'password123',
            'phone': '555-0104',
            'address': '321 Elm Street',
            'city': 'Houston',
            'postal_code': '77001'
        },
        {
            'first_name': 'Robert',
            'last_name': 'Wilson',
            'email': 'robert.wilson@email.com',
            'password': 'password123',
            'phone': '555-0105',
            'address': '654 Maple Drive',
            'city': 'Phoenix',
            'postal_code': '85001'
        }
    ]
    
    customers = []
    for customer_data in customers_data:
        customer = Customer(
            first_name=customer_data['first_name'],
            last_name=customer_data['last_name'],
            email=customer_data['email'],
            password_hash=generate_password_hash(customer_data['password']),
            phone=customer_data['phone'],
            address=customer_data['address'],
            city=customer_data['city'],
            postal_code=customer_data['postal_code']
        )
        customers.append(customer)
        db.session.add(customer)
    
    db.session.commit()
    print(f"Created {len(customers)} customers.")
    return customers

def create_restaurants():
    """Create 5 sample restaurants"""
    print("Creating restaurants...")
    
    restaurants_data = [
        {
            'name': 'Pizza Palace',
            'description': 'Authentic Italian pizzas and pasta dishes made with fresh ingredients',
            'address': '123 Main Street, Downtown',
            'phone': '555-1001',
            'email': 'info@pizzapalace.com',
            'cuisine_type': 'Italian',
            'rating': 4.5,
            'delivery_fee': 2.99,
            'minimum_order': 15.00,
            'delivery_time': 30
        },
        {
            'name': 'Burger Barn',
            'description': 'Gourmet burgers made with premium beef and fresh toppings',
            'address': '456 Oak Avenue, Midtown',
            'phone': '555-1002',
            'email': 'contact@burgerbarn.com',
            'cuisine_type': 'American',
            'rating': 4.3,
            'delivery_fee': 3.49,
            'minimum_order': 12.00,
            'delivery_time': 25
        },
        {
            'name': 'Sushi Zen',
            'description': 'Fresh sushi and Japanese cuisine prepared by master chefs',
            'address': '789 Pine Road, Eastside',
            'phone': '555-1003',
            'email': 'hello@sushizen.com',
            'cuisine_type': 'Japanese',
            'rating': 4.8,
            'delivery_fee': 4.99,
            'minimum_order': 20.00,
            'delivery_time': 40
        },
        {
            'name': 'Taco Fiesta',
            'description': 'Authentic Mexican tacos, burritos, and traditional dishes',
            'address': '321 Elm Street, Westside',
            'phone': '555-1004',
            'email': 'orders@tacofiesta.com',
            'cuisine_type': 'Mexican',
            'rating': 4.2,
            'delivery_fee': 2.49,
            'minimum_order': 10.00,
            'delivery_time': 20
        },
        {
            'name': 'Golden Dragon',
            'description': 'Traditional Chinese cuisine with modern presentation',
            'address': '654 Maple Drive, Northside',
            'phone': '555-1005',
            'email': 'info@goldendragon.com',
            'cuisine_type': 'Chinese',
            'rating': 4.6,
            'delivery_fee': 3.99,
            'minimum_order': 18.00,
            'delivery_time': 35
        }
    ]
    
    restaurants = []
    for restaurant_data in restaurants_data:
        restaurant = Restaurant(**restaurant_data)
        restaurants.append(restaurant)
        db.session.add(restaurant)
    
    db.session.commit()
    print(f"Created {len(restaurants)} restaurants.")
    return restaurants

def create_menu_items(restaurants):
    """Create menu items for each restaurant"""
    print("Creating menu items...")
    
    menus_data = {
        'Pizza Palace': [
            {'name': 'Margherita Pizza', 'description': 'Fresh tomato, mozzarella, and basil', 'price': 14.99, 'category': 'Pizza'},
            {'name': 'Pepperoni Pizza', 'description': 'Classic pepperoni with mozzarella cheese', 'price': 16.99, 'category': 'Pizza'},
            {'name': 'Supreme Pizza', 'description': 'Pepperoni, sausage, peppers, onions, mushrooms', 'price': 19.99, 'category': 'Pizza'},
            {'name': 'Caesar Salad', 'description': 'Romaine lettuce with caesar dressing and croutons', 'price': 9.99, 'category': 'Salad'},
            {'name': 'Spaghetti Carbonara', 'description': 'Pasta with bacon, eggs, and parmesan', 'price': 15.99, 'category': 'Pasta'},
            {'name': 'Chicken Alfredo', 'description': 'Fettuccine with grilled chicken in alfredo sauce', 'price': 17.99, 'category': 'Pasta'},
            {'name': 'Garlic Bread', 'description': 'Toasted bread with garlic butter', 'price': 5.99, 'category': 'Appetizer'},
            {'name': 'Tiramisu', 'description': 'Traditional Italian dessert', 'price': 7.99, 'category': 'Dessert'}
        ],
        'Burger Barn': [
            {'name': 'Classic Burger', 'description': 'Beef patty with lettuce, tomato, onion, pickle', 'price': 11.99, 'category': 'Burger'},
            {'name': 'Cheeseburger', 'description': 'Classic burger with American cheese', 'price': 12.99, 'category': 'Burger'},
            {'name': 'BBQ Bacon Burger', 'description': 'Burger with BBQ sauce, bacon, and onion rings', 'price': 15.99, 'category': 'Burger'},
            {'name': 'Chicken Sandwich', 'description': 'Grilled chicken breast with mayo and lettuce', 'price': 12.99, 'category': 'Sandwich'},
            {'name': 'Buffalo Wings', 'description': 'Spicy buffalo chicken wings', 'price': 13.99, 'category': 'Appetizer'},
            {'name': 'Onion Rings', 'description': 'Beer-battered onion rings', 'price': 6.99, 'category': 'Side'},
            {'name': 'French Fries', 'description': 'Crispy golden fries', 'price': 4.99, 'category': 'Side'},
            {'name': 'Chocolate Shake', 'description': 'Thick chocolate milkshake', 'price': 5.99, 'category': 'Beverage'}
        ],
        'Sushi Zen': [
            {'name': 'California Roll', 'description': 'Crab, avocado, and cucumber roll', 'price': 8.99, 'category': 'Roll'},
            {'name': 'Spicy Tuna Roll', 'description': 'Spicy tuna with cucumber', 'price': 9.99, 'category': 'Roll'},
            {'name': 'Dragon Roll', 'description': 'Eel and cucumber topped with avocado', 'price': 14.99, 'category': 'Specialty Roll'},
            {'name': 'Salmon Nigiri', 'description': 'Fresh salmon over seasoned rice (2 pieces)', 'price': 6.99, 'category': 'Nigiri'},
            {'name': 'Tuna Sashimi', 'description': 'Fresh tuna slices (5 pieces)', 'price': 12.99, 'category': 'Sashimi'},
            {'name': 'Miso Soup', 'description': 'Traditional soybean soup', 'price': 3.99, 'category': 'Soup'},
            {'name': 'Edamame', 'description': 'Steamed and salted soybeans', 'price': 4.99, 'category': 'Appetizer'},
            {'name': 'Tempura Combo', 'description': 'Assorted vegetable and shrimp tempura', 'price': 16.99, 'category': 'Entree'}
        ],
        'Taco Fiesta': [
            {'name': 'Beef Tacos', 'description': 'Seasoned ground beef tacos (3 pieces)', 'price': 8.99, 'category': 'Taco'},
            {'name': 'Chicken Tacos', 'description': 'Grilled chicken tacos (3 pieces)', 'price': 9.99, 'category': 'Taco'},
            {'name': 'Fish Tacos', 'description': 'Grilled fish with cabbage slaw (3 pieces)', 'price': 11.99, 'category': 'Taco'},
            {'name': 'Beef Burrito', 'description': 'Large burrito with beef, rice, beans, cheese', 'price': 10.99, 'category': 'Burrito'},
            {'name': 'Chicken Quesadilla', 'description': 'Grilled tortilla with chicken and cheese', 'price': 9.99, 'category': 'Quesadilla'},
            {'name': 'Nachos Supreme', 'description': 'Tortilla chips with cheese, meat, and toppings', 'price': 12.99, 'category': 'Appetizer'},
            {'name': 'Guacamole & Chips', 'description': 'Fresh guacamole with tortilla chips', 'price': 6.99, 'category': 'Appetizer'},
            {'name': 'Churros', 'description': 'Fried dough pastry with cinnamon sugar', 'price': 5.99, 'category': 'Dessert'}
        ],
        'Golden Dragon': [
            {'name': 'General Tso Chicken', 'description': 'Sweet and spicy battered chicken', 'price': 14.99, 'category': 'Chicken'},
            {'name': 'Sweet & Sour Pork', 'description': 'Pork with pineapple and peppers', 'price': 13.99, 'category': 'Pork'},
            {'name': 'Beef & Broccoli', 'description': 'Tender beef with fresh broccoli', 'price': 15.99, 'category': 'Beef'},
            {'name': 'Kung Pao Chicken', 'description': 'Spicy chicken with peanuts', 'price': 14.99, 'category': 'Chicken'},
            {'name': 'Fried Rice', 'description': 'Wok-fried rice with eggs and vegetables', 'price': 8.99, 'category': 'Rice'},
            {'name': 'Lo Mein Noodles', 'description': 'Soft noodles with vegetables', 'price': 10.99, 'category': 'Noodles'},
            {'name': 'Spring Rolls', 'description': 'Crispy vegetable spring rolls (4 pieces)', 'price': 6.99, 'category': 'Appetizer'},
            {'name': 'Wonton Soup', 'description': 'Pork wontons in clear broth', 'price': 7.99, 'category': 'Soup'}
        ]
    }
    
    menu_items = []
    for restaurant in restaurants:
        restaurant_menu = menus_data.get(restaurant.name, [])
        for item_data in restaurant_menu:
            menu_item = MenuItem(
                name=item_data['name'],
                description=item_data['description'],
                price=item_data['price'],
                category=item_data['category'],
                restaurant_id=restaurant.id,
                available=True,
                preparation_time=random.randint(10, 25)
            )
            menu_items.append(menu_item)
            db.session.add(menu_item)
    
    db.session.commit()
    print(f"Created {len(menu_items)} menu items.")
    return menu_items

def create_orders(customers, restaurants, menu_items):
    """Create 20 sample orders"""
    print("Creating orders...")
    
    order_statuses = ['pending', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled']
    payment_methods = ['cash', 'card', 'online']
    
    orders = []
    for i in range(20):
        customer = random.choice(customers)
        restaurant = random.choice(restaurants)
        
        # Get menu items for this restaurant
        restaurant_menu_items = [item for item in menu_items if item.restaurant_id == restaurant.id]
        
        # Create order
        status = random.choice(order_statuses)
        payment_method = random.choice(payment_methods)
        
        # Calculate order amounts
        order_items_data = []
        total_amount = 0
        
        # Add 1-4 random menu items to the order
        num_items = random.randint(1, 4)
        selected_items = random.sample(restaurant_menu_items, min(num_items, len(restaurant_menu_items)))
        
        for menu_item in selected_items:
            quantity = random.randint(1, 3)
            item_total = menu_item.price * quantity
            total_amount += item_total
            
            order_items_data.append({
                'menu_item': menu_item,
                'quantity': quantity,
                'unit_price': menu_item.price,
                'total_price': item_total
            })
        
        # Calculate fees and final amount
        delivery_fee = restaurant.delivery_fee
        tax_rate = 0.08
        tax_amount = round(total_amount * tax_rate, 2)
        discount_amount = round(random.uniform(0, 5), 2) if random.random() < 0.3 else 0
        final_amount = round(total_amount + delivery_fee + tax_amount - discount_amount, 2)
        
        # Create order datetime (within last 30 days)
        order_date = datetime.utcnow() - timedelta(days=random.randint(0, 30))
        estimated_delivery = order_date + timedelta(minutes=restaurant.delivery_time)
        actual_delivery = None
        
        if status in ['delivered', 'cancelled']:
            if status == 'delivered':
                actual_delivery = estimated_delivery + timedelta(minutes=random.randint(-10, 15))
        
        order = Order(
            customer_id=customer.id,
            restaurant_id=restaurant.id,
            status=status,
            total_amount=total_amount,
            delivery_fee=delivery_fee,
            tax_amount=tax_amount,
            discount_amount=discount_amount,
            final_amount=final_amount,
            payment_method=payment_method,
            payment_status='completed' if status == 'delivered' else 'pending',
            delivery_address=f"{customer.address}, {customer.city}, {customer.postal_code}",
            delivery_instructions=random.choice([
                None,
                "Ring doorbell",
                "Leave at door",
                "Call when arrived",
                "Meet at lobby"
            ]),
            estimated_delivery_time=estimated_delivery,
            actual_delivery_time=actual_delivery,
            created_at=order_date,
            updated_at=order_date
        )
        
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Create order items
        for item_data in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                menu_item_id=item_data['menu_item'].id,
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                total_price=item_data['total_price'],
                special_instructions=random.choice([
                    None,
                    "Extra spicy",
                    "No onions", 
                    "Well done",
                    "Extra sauce",
                    "Light cheese"
                ])
            )
            db.session.add(order_item)
        
        orders.append(order)
    
    db.session.commit()
    print(f"Created {len(orders)} orders with order items.")
    return orders

def initialize_database():
    """Main function to initialize the database"""
    print("Initializing Restaurant Order API Database...")
    print("=" * 50)
    
    with app.app_context():
        # Drop all tables and recreate them
        print("Creating database tables...")
        db.drop_all()
        db.create_all()
        print("Database tables created successfully!")
        
        # Create sample data
        customers = create_customers()
        restaurants = create_restaurants()
        menu_items = create_menu_items(restaurants)
        orders = create_orders(customers, restaurants, menu_items)
        
        print(f"\nDatabase initialization completed successfully!")
        print(f"Created:")
        print(f"  - {len(customers)} customers")
        print(f"  - {len(restaurants)} restaurants")
        print(f"  - {len(menu_items)} menu items")
        print(f"  - {len(orders)} orders")
        
        # Print login credentials for testing
        print(f"\nSample customer login credentials (all passwords: password123):")
        for customer in customers[:3]:  # Show first 3 customers
            print(f"Email: {customer.email}")

if __name__ == '__main__':
    initialize_database()