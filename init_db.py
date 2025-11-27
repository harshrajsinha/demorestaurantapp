#!/usr/bin/env python3
"""
Database initialization script for the Restaurant Order API
This script initializes the database and seeds it with sample data.

Usage:
    python init_db.py
"""

import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import after path setup
from seed_data import seed_database

if __name__ == '__main__':
    print("Initializing Restaurant Order API Database...")
    print("=" * 50)
    
    try:
        seed_database()
        print("\n" + "=" * 50)
        print("Database initialization completed successfully!")
        print("\nYou can now start the API server with:")
        print("python app.py")
        print("\nOr use the batch file:")
        print("start_server.bat")
        
    except Exception as e:
        print(f"\nError initializing database: {e}")
        sys.exit(1)