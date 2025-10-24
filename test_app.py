#!/usr/bin/env python3
"""
Test script for MittiWeb Flask application
"""

import requests
import json
import time

def test_flask_app():
    base_url = "http://localhost:5000"
    
    print("🧪 Testing MittiWeb Flask Application")
    print("=" * 50)
    
    # Test 1: Home page
    print("\n1. Testing home page...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Home page loads successfully")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask app. Make sure it's running on port 5000")
        return False
    
    # Test 2: Template previews
    print("\n2. Testing template previews...")
    templates = ['restaurant', 'salon', 'grocery']
    for template in templates:
        try:
            response = requests.get(f"{base_url}/preview/{template}")
            if response.status_code == 200:
                print(f"✅ {template} preview loads successfully")
            else:
                print(f"❌ {template} preview failed: {response.status_code}")
        except Exception as e:
            print(f"❌ {template} preview error: {e}")
    
    # Test 3: Contact form API
    print("\n3. Testing contact form API...")
    test_data = {
        "name": "Test User",
        "phone": "9876543210",
        "business_type": "Restaurant",
        "message": "This is a test message"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/contact",
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        if response.status_code == 200:
            result = response.json()
            print("✅ Contact form API works successfully")
            print(f"   Response: {result.get('message', 'No message')}")
        else:
            print(f"❌ Contact form API failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Contact form API error: {e}")
    
    # Test 4: Admin panel
    print("\n4. Testing admin panel...")
    try:
        response = requests.get(f"{base_url}/admin")
        if response.status_code == 200:
            print("✅ Admin panel loads successfully")
        else:
            print(f"❌ Admin panel failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Admin panel error: {e}")
    
    # Test 5: Contact submissions API
    print("\n5. Testing contact submissions API...")
    try:
        response = requests.get(f"{base_url}/api/admin/contacts")
        if response.status_code == 200:
            contacts = response.json()
            print(f"✅ Contact submissions API works - {len(contacts)} submissions found")
        else:
            print(f"❌ Contact submissions API failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Contact submissions API error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Testing completed!")
    print("\nTo run the application:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the app: python app.py")
    print("3. Visit: http://localhost:5000")
    print("4. Admin panel: http://localhost:5000/admin")

if __name__ == "__main__":
    test_flask_app()

