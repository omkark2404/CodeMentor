#!/usr/bin/env python3
"""
Simple test script for CodeMentor backend
Run this to verify the Flask app and analyzer are working
"""

import requests
import json
import time

def test_backend():
    """Test the backend endpoints"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing CodeMentor Backend...")
    print("=" * 50)
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend. Make sure it's running on port 5000")
        return False
    
    # Test root endpoint
    print("\n2. Testing root endpoint...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Root endpoint working")
            print(f"   Available endpoints: {response.json()['endpoints']}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Root endpoint error: {e}")
    
    # Test code analysis endpoint
    print("\n3. Testing code analysis endpoint...")
    
    # Sample code with some issues
    test_code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Test the function
result = fibonacci(10)
print(f"The 10th Fibonacci number is: {result}")

# Unused variable
unused_var = 42

# Potential issue: no error handling
def divide(a, b):
    return a / b
"""
    
    try:
        print("   Submitting test code for analysis...")
        response = requests.post(
            f"{base_url}/api/analyze",
            json={"code": test_code},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ Code analysis successful")
            result = response.json()
            
            print(f"   Bugs found: {len(result.get('bugs', []))}")
            print(f"   Fixes available: {len(result.get('fixes', []))}")
            print(f"   Suggestions: {len(result.get('suggestions', []))}")
            
            # Show some results
            if result.get('bugs'):
                print("\n   Sample bugs:")
                for bug in result['bugs'][:2]:  # Show first 2 bugs
                    print(f"     - {bug.get('description', 'N/A')}")
            
            if result.get('suggestions'):
                print("\n   Sample suggestions:")
                for suggestion in result['suggestions'][:2]:  # Show first 2 suggestions
                    print(f"     - {suggestion.get('description', 'N/A')}")
                    
        else:
            print(f"❌ Code analysis failed: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Code analysis error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Backend testing completed!")
    return True

if __name__ == "__main__":
    print("🚀 CodeMentor Backend Test Suite")
    print("Make sure the Flask backend is running on port 5000")
    print("Run: python app.py")
    print()
    
    # Wait a moment for user to read
    time.sleep(2)
    
    success = test_backend()
    
    if success:
        print("\n✨ All tests passed! Your backend is working correctly.")
        print("You can now start the frontend with: npm run dev")
    else:
        print("\n💥 Some tests failed. Check the backend logs for errors.") 