# Restaurant Order API - Complete Documentation

## Overview
This is a comprehensive REST API for an online restaurant ordering system. The API handles customer registration, authentication, restaurant browsing, menu management, and order processing with full CRUD operations.

## Base URL
```
http://localhost:5000
```

## Authentication
The API uses JWT (JSON Web Tokens) for authentication. After successful login or registration, include the token in the Authorization header for protected endpoints:

```
Authorization: Bearer <your_jwt_token>
```

**Token Expiration:** 24 hours

---

## API Endpoints Documentation

### 1. Root Endpoint

#### `GET /`

**Description:** Welcome endpoint providing API information and available endpoint URLs

**Authentication:** Not required

**Parameters:** None

**Response Codes:**
- `200`: Success

**Response Format:**
```json
{
  "message": "Welcome to Restaurant Order API",
  "endpoints": {
    "auth": "/api/auth",
    "customers": "/api/customers", 
    "restaurants": "/api/restaurants",
    "orders": "/api/orders"
  }
}
```

---

### 2. Health Check

#### `GET /api/health`

**Description:** Check the health status of the API server

**Authentication:** Not required

**Parameters:** None

**Response Codes:**
- `200`: Server is healthy

**Response Format:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-02T10:30:00.000Z"
}
```

---

## Authentication Endpoints

### 3. Customer Registration

#### `POST /api/auth/register`

**Description:** Register a new customer account in the system

**Authentication:** Not required

**Request Headers:**
- `Content-Type: application/json` (required)

**Request Body Parameters:**

| Parameter | Type | Required | Max Length | Description | Validation Rules |
|-----------|------|----------|------------|-------------|------------------|
| `first_name` | string | ✅ Yes | 50 chars | Customer's first name | Non-empty string |
| `last_name` | string | ✅ Yes | 50 chars | Customer's last name | Non-empty string |
| `email` | string | ✅ Yes | 120 chars | Valid email address | Valid email format, unique |
| `password` | string | ✅ Yes | - | Account password | Minimum 6 characters |
| `phone` | string | ❌ No | 20 chars | Phone number | Optional |
| `address` | string | ❌ No | - | Street address | Optional |
| `city` | string | ❌ No | 50 chars | City name | Optional |
| `postal_code` | string | ❌ No | 10 chars | Postal/ZIP code | Optional |

**Validation Rules:**
- Email must be valid format (regex validated)
- Password must be at least 6 characters
- Email must be unique (not already registered)
- All required fields must be non-empty

**Response Codes:**
- `201`: Registration successful
- `400`: Invalid input data
- `409`: Email already exists
- `500`: Server error

**Success Response:**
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
    "created_at": "2025-11-02T10:30:00.000Z"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

### 4. Customer Login

#### `POST /api/auth/login`

**Description:** Authenticate a customer and return access token

**Authentication:** Not required

**Request Headers:**
- `Content-Type: application/json` (required)

**Request Body Parameters:**

| Parameter | Type | Required | Description | Validation Rules |
|-----------|------|----------|-------------|------------------|
| `email` | string | ✅ Yes | Customer's registered email | Must be registered email |
| `password` | string | ✅ Yes | Customer's password | Must match stored password |

**Validation Rules:**
- Both email and password must be provided
- Customer account must exist and be active
- Password must match stored hash

**Response Codes:**
- `200`: Login successful
- `400`: Missing email or password
- `401`: Invalid credentials or inactive account
- `500`: Server error

**Success Response:**
```json
{
  "message": "Login successful",
  "customer": { /* customer object */ },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

### 5. Get Customer Profile

#### `GET /api/auth/profile`

**Description:** Retrieve profile information of the currently authenticated customer

**Authentication:** ✅ Required (JWT token)

**Request Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Parameters:** None

**Response Codes:**
- `200`: Profile retrieved successfully
- `401`: Invalid or missing authentication token
- `404`: Customer not found
- `500`: Server error

**Success Response:**
```json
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
```

---

## Restaurant Endpoints

### 6. Get All Restaurants

#### `GET /api/restaurants`

**Description:** Retrieve a paginated list of active restaurants

**Authentication:** Not required

**Query Parameters:**

| Parameter | Type | Required | Default | Description | Validation Rules |
|-----------|------|----------|---------|-------------|------------------|
| `page` | integer | ❌ No | 1 | Page number for pagination | Must be > 0 |
| `per_page` | integer | ❌ No | 20 | Number of restaurants per page | 1-100 |

**Business Rules:**
- Only active restaurants are returned
- Results are ordered by rating (highest first)

**Response Codes:**
- `200`: Restaurants retrieved successfully
- `500`: Server error

**Success Response:**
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
```

---

### 7. Get Restaurant Details

#### `GET /api/restaurants/{restaurant_id}`

**Description:** Retrieve detailed information about a specific restaurant

**Authentication:** Not required

**Path Parameters:**

| Parameter | Type | Required | Description | Validation Rules |
|-----------|------|----------|-------------|------------------|
| `restaurant_id` | integer | ✅ Yes | Unique identifier of restaurant | Must be valid restaurant ID |

**Business Rules:**
- Restaurant must exist and be active

**Response Codes:**
- `200`: Restaurant details retrieved successfully
- `404`: Restaurant not found or inactive
- `500`: Server error

**Success Response:**
```json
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
```

---

### 8. Get Restaurant Menu

#### `GET /api/restaurants/{restaurant_id}/menu`

**Description:** Retrieve the complete menu for a specific restaurant, organized by categories

**Authentication:** Not required

**Path Parameters:**

| Parameter | Type | Required | Description | Validation Rules |
|-----------|------|----------|-------------|------------------|
| `restaurant_id` | integer | ✅ Yes | Unique identifier of restaurant | Must be valid restaurant ID |

**Business Rules:**
- Restaurant must exist and be active
- Only available menu items are returned
- Items are organized by category and sorted by name
- Items with no category are placed in "Other"

**Response Codes:**
- `200`: Menu retrieved successfully
- `404`: Restaurant not found or inactive
- `500`: Server error

**Success Response:**
```json
{
  "restaurant": { /* restaurant object */ },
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
      "Salad": [ /* more items */ ]
    },
    "total_items": 4
  }
}
```

---

## Order Endpoints

### 9. Place Order

#### `POST /api/orders/place`

**Description:** Create a new order for the authenticated customer

**Authentication:** ✅ Required (JWT token)

**Request Headers:**
- `Authorization: Bearer <jwt_token>` (required)
- `Content-Type: application/json` (required)

**Request Body Parameters:**

| Parameter | Type | Required | Description | Validation Rules |
|-----------|------|----------|-------------|------------------|
| `restaurant_id` | integer | ✅ Yes | ID of restaurant to order from | Must be valid, active restaurant |
| `items` | array | ✅ Yes | List of order items | Must contain at least 1 item |
| `items[].menu_item_id` | integer | ✅ Yes | ID of menu item | Must be valid, available item from restaurant |
| `items[].quantity` | integer | ✅ Yes | Quantity to order | Must be > 0 |
| `items[].special_instructions` | string | ❌ No | Special preparation notes | Optional text |
| `delivery_address` | string | ✅ Yes | Complete delivery address | Non-empty string |
| `delivery_instructions` | string | ❌ No | Instructions for delivery | Optional text |
| `payment_method` | string | ❌ No | Payment method | Default: "cash" |
| `discount_amount` | float | ❌ No | Discount amount to apply | Default: 0.0, must be >= 0 |

**Business Rules:**
- Restaurant must exist and be active
- All menu items must exist, be available, and belong to the restaurant
- Order total must meet restaurant's minimum order requirement
- Quantities must be positive integers

**Calculations:**
- Tax rate: 8% of subtotal
- Delivery fee: From restaurant settings
- Final amount: subtotal + delivery_fee + tax - discount
- Estimated delivery time: Current time + restaurant's delivery_time

**Response Codes:**
- `201`: Order placed successfully
- `400`: Invalid input data or business rule violation
- `401`: Invalid or missing authentication token
- `404`: Restaurant or menu item not found
- `500`: Server error

**Success Response:**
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
```

---

### 10. Get Order Details

#### `GET /api/orders/{order_id}`

**Description:** Retrieve detailed information about a specific order for the authenticated customer

**Authentication:** ✅ Required (JWT token)

**Request Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Path Parameters:**

| Parameter | Type | Required | Description | Validation Rules |
|-----------|------|----------|-------------|------------------|
| `order_id` | integer | ✅ Yes | Unique identifier of order | Must be valid order ID belonging to customer |

**Security Rules:**
- Customers can only access their own orders

**Response Codes:**
- `200`: Order details retrieved successfully
- `401`: Invalid or missing authentication token
- `404`: Order not found or doesn't belong to customer
- `500`: Server error

**Success Response:**
```json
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
```

---

### 11. Get Order History

#### `GET /api/orders/history`

**Description:** Retrieve paginated order history for the authenticated customer

**Authentication:** ✅ Required (JWT token)

**Request Headers:**
- `Authorization: Bearer <jwt_token>` (required)

**Query Parameters:**

| Parameter | Type | Required | Default | Description | Validation Rules |
|-----------|------|----------|---------|-------------|------------------|
| `page` | integer | ❌ No | 1 | Page number for pagination | Must be > 0 |
| `per_page` | integer | ❌ No | 10 | Number of orders per page | 1-50 |

**Business Rules:**
- Orders are returned in reverse chronological order (newest first)
- Only returns orders belonging to the authenticated customer

**Response Codes:**
- `200`: Order history retrieved successfully
- `401`: Invalid or missing authentication token
- `500`: Server error

**Success Response:**
```json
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
      "items": [ /* array of order items */ ]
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

## Data Models

### Order Status Flow

Orders progress through the following statuses:

1. **pending** - Order received, waiting for confirmation
2. **confirmed** - Restaurant confirmed the order
3. **preparing** - Order is being prepared
4. **out_for_delivery** - Order is on the way
5. **delivered** - Order delivered successfully
6. **cancelled** - Order was cancelled

### Payment Methods

Supported payment methods:
- `cash` - Cash on delivery (default)
- `card` - Credit/debit card
- `online` - Online payment

### Error Response Format

All error responses follow this consistent format:

```json
{
  "error": "Error description",
  "details": "Detailed error message (optional)"
}
```

Common HTTP status codes:
- `400`: Bad Request - Invalid input data
- `401`: Unauthorized - Authentication required/invalid
- `404`: Not Found - Resource not found
- `409`: Conflict - Resource already exists
- `500`: Internal Server Error - Server-side error

---

## Rate Limiting

Currently no rate limiting is implemented. In production, consider implementing:
- Per-IP rate limiting
- Per-user rate limiting for authenticated endpoints
- Different limits for different endpoint categories

---

## Sample Data

The application includes sample data:

### Sample Restaurants:
1. **Pizza Palace** (Italian)
   - Delivery fee: $2.99
   - Minimum order: $10.00
   - Delivery time: 30 minutes

2. **Burger Barn** (American)
   - Delivery fee: $2.99
   - Minimum order: $10.00
   - Delivery time: 30 minutes

### Sample Menu Items:
- Margherita Pizza: $12.99
- Pepperoni Pizza: $14.99
- Caesar Salad: $8.99
- Spaghetti Carbonara: $13.99
- Classic Burger: $9.99
- Cheese Burger: $10.99
- Chicken Wings: $11.99
- French Fries: $4.99

---

## Testing

Use the provided test script:
```bash
python test_api.py
```

Or import the Postman collection: `Restaurant_API.postman_collection.json`