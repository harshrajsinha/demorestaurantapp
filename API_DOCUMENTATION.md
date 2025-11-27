# Restaurant Order API Documentation

## Overview
A REST API for online restaurant ordering system with customer management, menu browsing, and order processing.

## Base URL
```
http://localhost:5000/api
```

## Authentication
The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## API Endpoints

### Health Check
```http
GET /api/health
```
Check if the API server is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-02T10:30:00"
}
```

---

### Authentication

#### Register Customer
```http
POST /api/auth/register
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe", 
  "email": "john@example.com",
  "password": "password123",
  "phone": "555-0123",
  "address": "123 Main St",
  "city": "Anytown",
  "postal_code": "12345"
}
```

**Response (201):**
```json
{
  "message": "Customer registered successfully",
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
    "created_at": "2025-11-02T10:30:00"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### Login Customer
```http
POST /api/auth/login
```

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "message": "Login successful",
  "customer": { ... },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### Get Profile
```http
GET /api/auth/profile
```
*Requires authentication*

**Response (200):**
```json
{
  "customer": {
    "id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    ...
  }
}
```

---

### Restaurants

#### Get All Restaurants
```http
GET /api/restaurants?page=1&per_page=20
```

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `per_page` (optional): Items per page (default: 20)

**Response (200):**
```json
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
      "is_active": true
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 2,
    "pages": 1
  }
}
```

#### Get Restaurant Details
```http
GET /api/restaurants/{restaurant_id}
```

**Response (200):**
```json
{
  "restaurant": {
    "id": 1,
    "name": "Pizza Palace",
    "description": "Authentic Italian pizzas and pasta",
    ...
  }
}
```

#### Get Restaurant Menu
```http
GET /api/restaurants/{restaurant_id}/menu
```

**Response (200):**
```json
{
  "restaurant": { ... },
  "menu": {
    "categories": {
      "Pizza": [
        {
          "id": 1,
          "name": "Margherita Pizza",
          "description": "Classic tomato and mozzarella",
          "price": 12.99,
          "category": "Pizza",
          "available": true,
          "preparation_time": 15,
          "restaurant_id": 1
        }
      ],
      "Salad": [ ... ]
    },
    "total_items": 4
  }
}
```

---

### Orders

#### Place Order
```http
POST /api/orders/place
```
*Requires authentication*

**Request Body:**
```json
{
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
  "payment_method": "card",
  "discount_amount": 0.00
}
```

**Response (201):**
```json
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
    "estimated_delivery_time": "2025-11-02T11:00:00",
    "created_at": "2025-11-02T10:30:00",
    "items": [
      {
        "id": 1,
        "menu_item_id": 1,
        "menu_item_name": "Margherita Pizza",
        "quantity": 2,
        "unit_price": 12.99,
        "total_price": 25.98,
        "special_instructions": "Extra cheese"
      },
      {
        "id": 2,
        "menu_item_id": 3,
        "menu_item_name": "Caesar Salad",
        "quantity": 1,
        "unit_price": 8.99,
        "total_price": 8.99,
        "special_instructions": ""
      }
    ]
  }
}
```

#### Get Order Details
```http
GET /api/orders/{order_id}
```
*Requires authentication*

**Response (200):**
```json
{
  "order": {
    "id": 1,
    "customer_id": 1,
    "restaurant_id": 1,
    "status": "pending",
    "total_amount": 34.97,
    "final_amount": 40.76,
    "items": [ ... ],
    ...
  }
}
```

#### Get Order History
```http
GET /api/orders/history?page=1&per_page=10
```
*Requires authentication*

**Query Parameters:**
- `page` (optional): Page number (default: 1)  
- `per_page` (optional): Orders per page (default: 10)

**Response (200):**
```json
{
  "orders": [
    {
      "id": 1,
      "status": "delivered",
      "final_amount": 40.76,
      "created_at": "2025-11-02T10:30:00",
      ...
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 10,
    "total": 5,
    "pages": 1
  }
}
```

---

## Order Status Flow

Orders progress through the following statuses:
1. **pending** - Order received, waiting for confirmation
2. **confirmed** - Restaurant confirmed the order
3. **preparing** - Order is being prepared
4. **out_for_delivery** - Order is on the way
5. **delivered** - Order delivered successfully
6. **cancelled** - Order was cancelled

---

## Error Responses

All error responses follow this format:

**400 Bad Request:**
```json
{
  "error": "Email and password are required"
}
```

**401 Unauthorized:**
```json
{
  "error": "Invalid email or password"
}
```

**404 Not Found:**
```json
{
  "error": "Restaurant not found"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Registration failed",
  "details": "Detailed error message"
}
```

---

## Sample Data

The application starts with sample data:

### Restaurants:
1. **Pizza Palace** (Italian cuisine)
   - Margherita Pizza - $12.99
   - Pepperoni Pizza - $14.99
   - Caesar Salad - $8.99
   - Spaghetti Carbonara - $13.99

2. **Burger Barn** (American cuisine)
   - Classic Burger - $9.99
   - Cheese Burger - $10.99
   - Chicken Wings - $11.99
   - French Fries - $4.99

---

## Testing the API

Use the provided `test_api.py` script to test all endpoints:

```bash
python test_api.py
```

Or use curl commands:

```bash
# Get restaurants
curl -X GET http://localhost:5000/api/restaurants

# Register customer
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"first_name":"John","last_name":"Doe","email":"john@example.com","password":"password123"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"password123"}'
```

---

## Running the Application

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Start the server:
   ```bash
   python restaurant_api.py
   ```
   
   Or on Windows:
   ```bash
   start_server.bat
   ```

3. Access the API at: `http://localhost:5000`