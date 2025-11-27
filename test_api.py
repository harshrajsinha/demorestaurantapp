import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:5000/api"

def test_api():
    """Test the restaurant ordering API"""
    
    print("🍕 Testing Restaurant Order API")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n1. Health Check")
    response = requests.get("http://localhost:5000/api/health")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {response.json()}")
    
    # Test 2: Get Restaurants
    print("\n2. Get Restaurants")
    response = requests.get(f"{BASE_URL}/restaurants")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        restaurants = response.json()
        print(f"Found {len(restaurants['restaurants'])} restaurants")
        for restaurant in restaurants['restaurants']:
            print(f"  - {restaurant['name']}: {restaurant['cuisine_type']}")
    
    # Test 3: Register a Customer
    print("\n3. Register Customer")
    customer_data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "password": "password123",
        "phone": "555-0123",
        "address": "123 Main St",
        "city": "Anytown"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=customer_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 201:
        result = response.json()
        print(f"Registered: {result['customer']['first_name']} {result['customer']['last_name']}")
        access_token = result['access_token']
        print(f"Token: {access_token[:30]}...")
    else:
        print(f"Error: {response.json()}")
        return
    
    # Test 4: Login
    print("\n4. Customer Login")
    login_data = {
        "email": "john.doe@example.com",
        "password": "password123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Login successful for: {result['customer']['email']}")
        access_token = result['access_token']
    
    # Headers for authenticated requests
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Test 5: Get Restaurant Menu
    print("\n5. Get Restaurant Menu")
    response = requests.get(f"{BASE_URL}/restaurants/1/menu")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        menu = response.json()
        print(f"Menu for: {menu['restaurant']['name']}")
        for category, items in menu['menu']['categories'].items():
            print(f"  {category}:")
            for item in items:
                print(f"    - {item['name']}: ${item['price']}")
    
    # Test 6: Place an Order
    print("\n6. Place Order")
    order_data = {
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
    }
    
    response = requests.post(f"{BASE_URL}/orders/place", json=order_data, headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 201:
        order = response.json()
        print(f"Order placed! Order ID: {order['order']['id']}")
        print(f"Total: ${order['order']['final_amount']}")
        print(f"Status: {order['order']['status']}")
        order_id = order['order']['id']
    else:
        print(f"Error: {response.json()}")
        return
    
    # Test 7: Get Order Details
    print("\n7. Get Order Details")
    response = requests.get(f"{BASE_URL}/orders/{order_id}", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        order = response.json()
        print(f"Order ID: {order['order']['id']}")
        print(f"Restaurant: {order['order']['restaurant_id']}")
        print(f"Items: {len(order['order']['items'])}")
        print(f"Total: ${order['order']['final_amount']}")
    
    # Test 8: Get Order History
    print("\n8. Get Order History")
    response = requests.get(f"{BASE_URL}/orders/history", headers=headers)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        history = response.json()
        print(f"Found {len(history['orders'])} orders in history")
    
    print("\n✅ API Test Complete!")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API server.")
        print("Make sure the Flask app is running on http://localhost:5000")
        print("Run: python restaurant_api.py")