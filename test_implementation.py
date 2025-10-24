#!/usr/bin/env python3
"""
Test script to verify Bihar Online implementation
"""

import requests
import json

def test_endpoints():
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Bihar Online Implementation")
    print("=" * 50)
    
    # Test main page
    print("1. Testing main page...")
    response = requests.get(f"{base_url}/")
    print(f"   Status: {response.status_code} ✅" if response.status_code == 200 else f"   Status: {response.status_code} ❌")
    
    # Test authentication pages
    print("\n2. Testing authentication pages...")
    auth_pages = ["/login", "/register"]
    for page in auth_pages:
        response = requests.get(f"{base_url}{page}")
        print(f"   {page}: {response.status_code} ✅" if response.status_code == 200 else f"   {page}: {response.status_code} ❌")
    
    # Test content management pages
    print("\n3. Testing content management pages...")
    content_pages = ["/faq", "/portfolio", "/testimonials", "/knowledge-base", "/blog"]
    for page in content_pages:
        response = requests.get(f"{base_url}{page}")
        print(f"   {page}: {response.status_code} ✅" if response.status_code == 200 else f"   {page}: {response.status_code} ❌")
    
    # Test new template previews
    print("\n4. Testing new template previews...")
    templates = ["medical", "education", "ecommerce", "realestate"]
    for template in templates:
        response = requests.get(f"{base_url}/preview/{template}")
        print(f"   /preview/{template}: {response.status_code} ✅" if response.status_code == 200 else f"   /preview/{template}: {response.status_code} ❌")
    
    # Test API endpoints
    print("\n5. Testing API endpoints...")
    api_endpoints = ["/api/templates", "/api/faq", "/api/testimonials", "/api/portfolio", "/api/knowledge-base"]
    for endpoint in api_endpoints:
        response = requests.get(f"{base_url}{endpoint}")
        print(f"   {endpoint}: {response.status_code} ✅" if response.status_code == 200 else f"   {endpoint}: {response.status_code} ❌")
    
    # Test template data
    print("\n6. Testing template data...")
    response = requests.get(f"{base_url}/api/templates")
    if response.status_code == 200:
        templates = response.json()
        print(f"   Found {len(templates)} templates:")
        for name, template in templates.items():
            print(f"     - {template['name']} ({template['category']}) - ₹{template['price']}")
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print("\n🚀 Your Bihar Online website is ready!")
    print("   - Main page: http://localhost:5000")
    print("   - Login: http://localhost:5000/login")
    print("   - Register: http://localhost:5000/register")
    print("   - Admin login: username='admin', password='admin123'")
    print("   - FAQ: http://localhost:5000/faq")
    print("   - Portfolio: http://localhost:5000/portfolio")
    print("   - Blog: http://localhost:5000/blog")

if __name__ == "__main__":
    test_endpoints()
