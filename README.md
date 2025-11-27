# Restaurant Order Management API

A demo Flask REST API for an online restaurant ordering system with customer management, restaurant browsing, menu management, and order processing.

## Features

- **Customer Management**: Registration, login, profile management
- **Restaurant Browsing**: View restaurants, search, filter by cuisine/rating
- **Menu Management**: Browse menus, search items, filter by category/price
- **Order Management**: Place orders, track status, view history, cancel orders
- **JWT Authentication**: Secure API endpoints with JSON Web Tokens
- **Order Calculation**: Calculate totals with tax, delivery fees, and discounts

## API Endpoints

### Authentication (`/api/auth`)
- `POST /register` - Register new customer
- `POST /login` - Customer login
- `GET /profile` - Get current customer profile (requires auth)
- `POST /change-password` - Change customer password (requires auth)

### Customer Management (`/api/customers`)
- `PUT /profile` - Update customer profile (requires auth)
- `POST /deactivate` - Deactivate customer account (requires auth)
- `GET /order-history` - Get customer's order history (requires auth)
- `GET /addresses` - Get saved addresses (requires auth)

### Restaurants (`/api/restaurants`)
- `GET /` - Get all restaurants (with filtering options)
- `GET /<id>` - Get specific restaurant
- `GET /<id>/menu` - Get restaurant menu
- `GET /<id>/menu/<item_id>` - Get specific menu item
- `GET /search` - Search restaurants
- `GET /menu/search` - Search menu items
- `GET /categories` - Get all menu categories

### Orders (`/api/orders`)
- `POST /place` - Place new order (requires auth)
- `GET /<id>` - Get specific order (requires auth)
- `PUT /<id>/status` - Update order status (requires auth)
- `POST /<id>/cancel` - Cancel order (requires auth)
- `GET /active` - Get active orders (requires auth)
- `POST /calculate` - Calculate order total (requires auth)
- `GET /track/<id>` - Track order status (requires auth)

## Setup Instructions

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the project**
   ```bash
   cd "c:\DAAS\MCP POC\demo rest api server"
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   
   On Windows:
   ```bash
   venv\Scripts\activate
   ```
   
   On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install required packages**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:5000`

### Sample Data

The application automatically creates sample data on first run:
- 2 sample restaurants (Pizza Palace, Burger Barn)
- Menu items for each restaurant
- You can register customers and place orders through the API

## Usage Examples

### 1. Register a Customer
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe", 
    "email": "john@example.com",
    "password": "password123",
    "phone": "555-0123",
    "address": "123 Main St",
    "city": "Anytown"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'
```

### 3. Get Restaurants
```bash
curl -X GET http://localhost:5000/api/restaurants/
```

### 4. Get Restaurant Menu
```bash
curl -X GET http://localhost:5000/api/restaurants/1/menu
```

### 5. Place an Order (requires authentication token)
```bash
curl -X POST http://localhost:5000/api/orders/place \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "restaurant_id": 1,
    "items": [
      {
        "menu_item_id": 1,
        "quantity": 2,
        "special_instructions": "Extra cheese"
      },
      {
        "menu_item_id": 3,
        "quantity": 1
      }
    ],
    "delivery_address": "123 Main St, Anytown",
    "delivery_instructions": "Ring doorbell",
    "payment_method": "card"
  }'
```

### 6. Track Order
```bash
curl -X GET http://localhost:5000/api/orders/track/1 \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Database Schema

The application uses SQLite database with the following models:

- **Customer**: User accounts and profiles
- **Restaurant**: Restaurant information and settings
- **MenuItem**: Menu items belonging to restaurants
- **Order**: Customer orders with status tracking
- **OrderItem**: Individual items within orders

## Configuration

Key configuration options in `app.py`:
- `SECRET_KEY`: Flask secret key for sessions
- `JWT_SECRET_KEY`: Secret key for JWT tokens
- `SQLALCHEMY_DATABASE_URI`: Database connection string
- `JWT_ACCESS_TOKEN_EXPIRES`: Token expiration time

## Development Notes

- The application uses JWT for authentication
- All monetary values are stored as floats (in production, consider using Decimal)
- Order status progression: pending → confirmed → preparing → out_for_delivery → delivered
- Tax rate is set to 8% (configurable)
- Sample data is created automatically on first run

## API Response Format

All API responses follow a consistent JSON format:
```json
{
  "message": "Success message",
  "data": { ... },
  "error": "Error message (if any)"
}
```

## Security Features

- Password hashing using Werkzeug's security utilities
- JWT token-based authentication
- Input validation and sanitization
- SQL injection prevention through SQLAlchemy ORM
- Email format validation

## Future Enhancements

- Payment gateway integration
- Real-time order tracking with WebSocket
- Push notifications
- Restaurant admin panel
- Order rating and review system
- Coupon and discount management
- Multiple delivery addresses per customer