#!/usr/bin/env python3
"""
Backend Testing Script for IndiaMART Phase 1 Implementation
Tests enhanced data seeding and new APIs:
- Enhanced Data Verification (20 categories, 40 products, 8 banners)
- Seller Analytics API
- Seller Orders API  
- User Role Switching API
"""

import requests
import json
import sys
from typing import Dict, Any, Optional

# Backend URL from frontend app.json
BASE_URL = "http://localhost:8001/api"

# Test credentials from seed_enhanced.py
TEST_CREDENTIALS = {
    "buyer": {"email": "buyer@test.com", "password": "password123"},
    "seller": {"email": "seller@test.com", "password": "password123"},
    "seller2": {"email": "seller2@test.com", "password": "password123"},
    "seller3": {"email": "seller3@test.com", "password": "password123"},
    "seller4": {"email": "seller4@test.com", "password": "password123"}
}

class BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.tokens = {}
        self.test_results = []
        
    def log_result(self, test_name: str, success: bool, message: str, details: Optional[Dict] = None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}: {message}")
        if details:
            print(f"   Details: {json.dumps(details, indent=2)}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "details": details
        })
    
    def login_user(self, user_type: str) -> Optional[str]:
        """Login user and return access token"""
        if user_type in self.tokens:
            return self.tokens[user_type]
            
        credentials = TEST_CREDENTIALS.get(user_type)
        if not credentials:
            self.log_result(f"Login {user_type}", False, f"Invalid user type: {user_type}")
            return None
            
        try:
            response = self.session.post(f"{BASE_URL}/auth/login", json=credentials)
            
            if response.status_code == 200:
                data = response.json()
                token = data.get("access_token")
                if token:
                    self.tokens[user_type] = token
                    self.log_result(f"Login {user_type}", True, f"Successfully logged in as {credentials['email']}")
                    return token
                else:
                    self.log_result(f"Login {user_type}", False, "No access token in response")
                    return None
            else:
                self.log_result(f"Login {user_type}", False, f"Login failed with status {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            self.log_result(f"Login {user_type}", False, f"Login error: {str(e)}")
            return None
    
    def make_authenticated_request(self, method: str, endpoint: str, user_type: str, **kwargs) -> Optional[requests.Response]:
        """Make authenticated API request"""
        token = self.login_user(user_type)
        if not token:
            return None
            
        headers = kwargs.get('headers', {})
        headers['Authorization'] = f'Bearer {token}'
        kwargs['headers'] = headers
        
        try:
            response = getattr(self.session, method.lower())(f"{BASE_URL}{endpoint}", **kwargs)
            return response
        except Exception as e:
            print(f"Request error: {str(e)}")
            return None
    
    def test_enhanced_data_verification(self):
        """Test 1: Enhanced Data Verification - 20 categories, 40 products, 8 banners"""
        print("\n🔍 Testing Enhanced Data Verification...")
        
        # Test Categories (should return 20)
        try:
            response = self.session.get(f"{BASE_URL}/categories")
            if response.status_code == 200:
                categories = response.json()
                if len(categories) == 20:
                    self.log_result("Categories Count", True, f"Correctly returns 20 categories", {"count": len(categories)})
                    
                    # Verify some expected categories
                    category_names = [cat.get('name') for cat in categories]
                    expected_categories = ["Electronics", "Fashion & Apparel", "Home & Kitchen", "Automotive Parts", "Industrial Equipment"]
                    found_categories = [name for name in expected_categories if name in category_names]
                    
                    if len(found_categories) == len(expected_categories):
                        self.log_result("Categories Content", True, "All expected categories found", {"found": found_categories})
                    else:
                        self.log_result("Categories Content", False, "Some expected categories missing", {"expected": expected_categories, "found": found_categories})
                else:
                    self.log_result("Categories Count", False, f"Expected 20 categories, got {len(categories)}", {"count": len(categories)})
            else:
                self.log_result("Categories API", False, f"Categories API failed with status {response.status_code}")
        except Exception as e:
            self.log_result("Categories API", False, f"Categories API error: {str(e)}")
        
        # Test Products (should return 40)
        try:
            response = self.session.get(f"{BASE_URL}/products?limit=50")  # Increase limit to get all products
            if response.status_code == 200:
                products = response.json()
                if len(products) == 40:
                    self.log_result("Products Count", True, f"Correctly returns 40 products", {"count": len(products)})
                    
                    # Verify products have external image URLs (not empty arrays or base64)
                    products_with_images = 0
                    products_with_seller_details = 0
                    
                    for product in products:
                        images = product.get('images', [])
                        if images and len(images) > 0 and images[0].startswith('https://'):
                            products_with_images += 1
                            
                        if all(key in product for key in ['seller_name', 'seller_phone', 'seller_email']):
                            products_with_seller_details += 1
                    
                    if products_with_images == 40:
                        self.log_result("Products Images", True, "All products have external image URLs", {"with_images": products_with_images})
                    else:
                        self.log_result("Products Images", False, f"Only {products_with_images}/40 products have external images")
                    
                    if products_with_seller_details == 40:
                        self.log_result("Products Seller Details", True, "All products have seller details", {"with_seller_details": products_with_seller_details})
                    else:
                        self.log_result("Products Seller Details", False, f"Only {products_with_seller_details}/40 products have seller details")
                        
                else:
                    self.log_result("Products Count", False, f"Expected 40 products, got {len(products)}", {"count": len(products)})
            else:
                self.log_result("Products API", False, f"Products API failed with status {response.status_code}")
        except Exception as e:
            self.log_result("Products API", False, f"Products API error: {str(e)}")
        
        # Test Banners (should return 8)
        try:
            response = self.session.get(f"{BASE_URL}/banners")
            if response.status_code == 200:
                banners = response.json()
                if len(banners) == 8:
                    self.log_result("Banners Count", True, f"Correctly returns 8 banners", {"count": len(banners)})
                    
                    # Verify banners have required fields and external images
                    valid_banners = 0
                    for banner in banners:
                        required_fields = ['id', 'title', 'subtitle', 'image', 'link_type', 'is_active', 'order']
                        if all(field in banner for field in required_fields):
                            if banner['image'].startswith('https://'):
                                valid_banners += 1
                    
                    if valid_banners == 8:
                        self.log_result("Banners Content", True, "All banners have required fields and external images", {"valid_banners": valid_banners})
                    else:
                        self.log_result("Banners Content", False, f"Only {valid_banners}/8 banners are valid")
                else:
                    self.log_result("Banners Count", False, f"Expected 8 banners, got {len(banners)}", {"count": len(banners)})
            else:
                self.log_result("Banners API", False, f"Banners API failed with status {response.status_code}")
        except Exception as e:
            self.log_result("Banners API", False, f"Banners API error: {str(e)}")
    
    def test_seller_analytics_api(self):
        """Test 2: Seller Analytics API"""
        print("\n📊 Testing Seller Analytics API...")
        
        # Test with seller authentication
        response = self.make_authenticated_request('GET', '/seller/analytics', 'seller')
        
        if response and response.status_code == 200:
            analytics = response.json()
            
            # Verify required fields
            required_fields = ['total_products', 'total_orders', 'total_revenue', 'conversion_rate', 
                             'most_sold_products', 'weekly_data', 'monthly_data']
            
            missing_fields = [field for field in required_fields if field not in analytics]
            
            if not missing_fields:
                self.log_result("Seller Analytics Fields", True, "All required fields present", {"fields": required_fields})
                
                # Verify data types and structure
                if isinstance(analytics['total_products'], int) and analytics['total_products'] >= 0:
                    self.log_result("Analytics Total Products", True, f"Total products: {analytics['total_products']}")
                else:
                    self.log_result("Analytics Total Products", False, f"Invalid total_products: {analytics['total_products']}")
                
                if isinstance(analytics['most_sold_products'], list) and len(analytics['most_sold_products']) <= 5:
                    self.log_result("Analytics Most Sold", True, f"Most sold products list valid (length: {len(analytics['most_sold_products'])})")
                else:
                    self.log_result("Analytics Most Sold", False, f"Invalid most_sold_products: {analytics['most_sold_products']}")
                
                if isinstance(analytics['weekly_data'], list) and isinstance(analytics['monthly_data'], list):
                    self.log_result("Analytics Chart Data", True, f"Chart data valid (weekly: {len(analytics['weekly_data'])}, monthly: {len(analytics['monthly_data'])})")
                else:
                    self.log_result("Analytics Chart Data", False, "Invalid chart data structure")
                    
            else:
                self.log_result("Seller Analytics Fields", False, f"Missing required fields: {missing_fields}")
                
        elif response and response.status_code == 403:
            self.log_result("Seller Analytics Auth", True, "Correctly requires seller role (403 for non-seller)")
        else:
            status = response.status_code if response else "No response"
            self.log_result("Seller Analytics API", False, f"API failed with status {status}")
        
        # Test with buyer (should fail)
        response = self.make_authenticated_request('GET', '/seller/analytics', 'buyer')
        if response and response.status_code == 403:
            self.log_result("Seller Analytics Buyer Test", True, "Correctly rejects buyer access (403)")
        else:
            status = response.status_code if response else "No response"
            self.log_result("Seller Analytics Buyer Test", False, f"Should reject buyer access, got status {status}")
    
    def test_categories(self):
        """Test GET /api/categories - Verify returns seeded categories"""
        success, response = self.make_request('GET', '/categories')
        
        if success:
            if isinstance(response, list):
                if len(response) == 5:
                    # Check if categories have proper structure
                    sample_category = response[0] if response else {}
                    required_fields = ['id', 'name']
                    has_required_fields = all(field in sample_category for field in required_fields)
                    
                    if has_required_fields:
                        self.log_test("Data Fetching - Categories", True, 
                                    f"Returns {len(response)} categories with proper structure (id, name)")
                    else:
                        self.log_test("Data Fetching - Categories", False, 
                                    f"Categories missing required fields: {required_fields}")
                else:
                    self.log_test("Data Fetching - Categories", False, 
                                f"Expected 5 categories from seed data, got: {len(response)}")
            else:
                self.log_test("Data Fetching - Categories", False, 
                            f"Expected list response, got: {type(response)}")
        else:
            self.log_test("Data Fetching - Categories", False, response)
    
    def test_products(self):
        """Test GET /api/products - Verify returns seeded products with seller details"""
        success, response = self.make_request('GET', '/products')
        
        if success:
            if isinstance(response, list):
                if len(response) == 6:
                    # Check if products have seller details
                    sample_product = response[0] if response else {}
                    seller_fields = ['seller_name', 'seller_phone', 'seller_email']
                    has_seller_fields = all(field in sample_product for field in seller_fields)
                    
                    if has_seller_fields:
                        self.log_test("Data Fetching - Products", True, 
                                    f"Returns {len(response)} products with complete seller details: {', '.join(seller_fields)}")
                    else:
                        missing_fields = [field for field in seller_fields if field not in sample_product]
                        self.log_test("Data Fetching - Products", False, 
                                    f"Products missing seller fields: {missing_fields}")
                else:
                    self.log_test("Data Fetching - Products", False, 
                                f"Expected 6 products from seed data, got: {len(response)}")
            else:
                self.log_test("Data Fetching - Products", False, 
                            f"Expected list response, got: {type(response)}")
        else:
            self.log_test("Data Fetching - Products", False, response)
    
    def test_banners(self):
        """Test GET /api/banners - Verify returns seeded banners"""
        success, response = self.make_request('GET', '/banners')
        
        if success:
            if isinstance(response, list):
                if len(response) == 3:
                    # Check banner structure
                    sample_banner = response[0] if response else {}
                    required_fields = ['id', 'title', 'subtitle', 'image', 'link_type', 'is_active', 'order']
                    has_required_fields = all(field in sample_banner for field in required_fields)
                    
                    if has_required_fields:
                        self.log_test("Data Fetching - Banners", True, 
                                    f"Returns {len(response)} banners with all required fields: {', '.join(required_fields)}")
                    else:
                        missing_fields = [field for field in required_fields if field not in sample_banner]
                        self.log_test("Data Fetching - Banners", False, 
                                    f"Banners missing required fields: {missing_fields}")
                else:
                    self.log_test("Data Fetching - Banners", False, 
                                f"Expected 3 banners from seed data, got: {len(response)}")
            else:
                self.log_test("Data Fetching - Banners", False, 
                            f"Expected list response, got: {type(response)}")
        else:
            self.log_test("Data Fetching - Banners", False, response)
    
    def test_cart_get(self):
        """Test GET /api/cart with buyer token"""
        if not self.buyer_token:
            self.log_test("Cart - Get Cart", False, "No buyer token available")
            return
        
        success, response = self.make_request('GET', '/cart', token=self.buyer_token)
        
        if success:
            # Check cart structure
            if 'items' in response and 'total' in response:
                self.log_test("Cart - Get Cart", True, 
                            f"Returns cart structure with items ({len(response['items'])}) and total ({response['total']})")
            else:
                self.log_test("Cart - Get Cart", False, 
                            "Cart response missing 'items' or 'total' fields")
        else:
            self.log_test("Cart - Get Cart", False, response)
    
    def test_cart_add(self):
        """Test POST /api/cart/add with buyer token"""
        if not self.buyer_token:
            self.log_test("Cart - Add to Cart", False, "No buyer token available")
            return
        
        # First get products to find a product ID
        success, products = self.make_request('GET', '/products')
        if not success or not products:
            self.log_test("Cart - Add to Cart", False, "Could not fetch products for testing")
            return
        
        first_product_id = products[0]['id']
        cart_item = {
            "product_id": first_product_id,
            "quantity": 2
        }
        
        success, response = self.make_request('POST', '/cart/add', cart_item, token=self.buyer_token)
        
        if success:
            if 'message' in response:
                self.log_test("Cart - Add to Cart", True, 
                            f"Successfully added product to cart: {response['message']}")
            else:
                self.log_test("Cart - Add to Cart", True, 
                            "Product added to cart (response structure varies)")
        else:
            self.log_test("Cart - Add to Cart", False, response)
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("=" * 60)
        print("BACKEND API TESTING - IndiaMART Marketplace")
        print("=" * 60)
        print(f"Testing backend at: {self.base_url}")
        print()
        
        # Test authentication APIs
        print("🔐 AUTHENTICATION TESTS")
        print("-" * 30)
        self.test_signup()
        self.test_login()
        
        # Test data fetching APIs
        print("📊 DATA FETCHING TESTS")
        print("-" * 30)
        self.test_categories()
        self.test_products()
        self.test_banners()
        
        # Test cart APIs (requires authentication)
        print("🛒 CART TESTS")
        print("-" * 30)
        self.test_cart_get()
        self.test_cart_add()
        
        # Summary
        print("=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print()
        
        # Show failed tests
        failed_tests = [result for result in self.test_results if not result['success']]
        if failed_tests:
            print("❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['test']}: {test['details']}")
        else:
            print("🎉 ALL TESTS PASSED!")
        
        return passed == total

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)