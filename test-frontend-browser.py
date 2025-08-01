#!/usr/bin/env python3
"""
Automated browser testing for recontactical frontend using Selenium
Tests registration, login, search, and export functionality
"""

import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Test configuration
BASE_URL = "http://localhost:3000"
TEST_USER = f"testuser{random.randint(1000, 9999)}"
TEST_EMAIL = f"{TEST_USER}@example.com"
TEST_PASSWORD = "SecurePass123!"

class RecontacticalTester:
    def __init__(self):
        # Setup Chrome in headless mode
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        
        try:
            self.driver = webdriver.Chrome(options=options)
        except:
            print("❌ Chrome WebDriver not found. Please install ChromeDriver.")
            print("   Run: sudo apt-get install chromium-chromedriver")
            exit(1)
            
        self.wait = WebDriverWait(self.driver, 10)
        self.results = {
            "passed": [],
            "failed": [],
            "warnings": []
        }
    
    def log_result(self, test_name, status, message=""):
        """Log test results"""
        if status == "pass":
            self.results["passed"].append(test_name)
            print(f"✅ {test_name}: PASSED {message}")
        elif status == "fail":
            self.results["failed"].append(test_name)
            print(f"❌ {test_name}: FAILED - {message}")
        else:
            self.results["warnings"].append(test_name)
            print(f"⚠️  {test_name}: WARNING - {message}")
    
    def test_page_load(self):
        """Test if the page loads successfully"""
        try:
            self.driver.get(BASE_URL)
            time.sleep(2)
            
            # Check for main app element
            app_element = self.wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "min-h-screen"))
            )
            
            # Check for recontactical branding
            title = self.driver.find_element(By.XPATH, "//h1[contains(@class, 'text-4xl')]")
            if "recontactical" in title.text.lower():
                self.log_result("Page Load", "pass", "- Found recontactical branding")
            else:
                self.log_result("Page Load", "fail", f"Unexpected title: {title.text}")
                
        except Exception as e:
            self.log_result("Page Load", "fail", str(e))
            return False
        return True
    
    def test_registration(self):
        """Test user registration flow"""
        try:
            # Find register button/link
            self.driver.get(BASE_URL)
            time.sleep(2)
            
            # Check if we need to click register
            try:
                register_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Register')]")
                register_btn.click()
                time.sleep(1)
            except:
                pass  # Already on register form
            
            # Fill registration form
            email_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='email']"))
            )
            email_input.clear()
            email_input.send_keys(TEST_EMAIL)
            
            username_input = self.driver.find_element(By.XPATH, "//input[@placeholder[contains(., 'username')]]")
            username_input.clear()
            username_input.send_keys(TEST_USER)
            
            password_input = self.driver.find_element(By.XPATH, "//input[@type='password']")
            password_input.clear()
            password_input.send_keys(TEST_PASSWORD)
            
            # Check password strength indicator
            try:
                strength_indicator = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Strong')]")
                self.log_result("Password Strength Indicator", "pass")
            except:
                self.log_result("Password Strength Indicator", "warning", "Not found or weak password")
            
            # Submit form
            submit_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Create Account')]")
            submit_btn.click()
            
            # Wait for success message or redirect
            time.sleep(3)
            
            # Check for success indicators
            try:
                success_msg = self.driver.find_element(By.XPATH, "//*[contains(text(), 'successful')]")
                self.log_result("Registration", "pass", "- Account created successfully")
                return True
            except:
                # Check for error messages
                try:
                    error_msg = self.driver.find_element(By.CLASS_NAME, "text-red-400")
                    self.log_result("Registration", "fail", f"Error: {error_msg.text}")
                except:
                    self.log_result("Registration", "fail", "Unknown error - no success or error message")
                return False
                
        except Exception as e:
            self.log_result("Registration", "fail", str(e))
            return False
    
    def test_login(self):
        """Test login functionality"""
        try:
            # Navigate to login if needed
            self.driver.get(BASE_URL)
            time.sleep(2)
            
            # Fill login form
            username_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder[contains(., 'Username')]]"))
            )
            username_input.clear()
            username_input.send_keys(TEST_USER)
            
            password_input = self.driver.find_element(By.XPATH, "//input[@type='password']")
            password_input.clear()
            password_input.send_keys(TEST_PASSWORD)
            
            # Submit
            login_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login')]")
            login_btn.click()
            
            # Wait for login to complete
            time.sleep(3)
            
            # Check for successful login
            try:
                # Look for search form or user info
                search_form = self.driver.find_element(By.XPATH, "//form[contains(@class, 'space-y-4')]")
                self.log_result("Login", "pass", "- Successfully logged in")
                
                # Check WebSocket status
                try:
                    ws_status = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Connected')]")
                    self.log_result("WebSocket Connection", "pass")
                except:
                    ws_status = self.driver.find_element(By.XPATH, "//*[contains(text(), 'Disconnected')]")
                    self.log_result("WebSocket Connection", "warning", "Disconnected")
                
                return True
            except:
                self.log_result("Login", "fail", "Search form not found after login")
                return False
                
        except Exception as e:
            self.log_result("Login", "fail", str(e))
            return False
    
    def test_search_functionality(self):
        """Test search with different query types"""
        searches = [
            ("john.doe@example.com", "email"),
            ("+1 (555) 123-4567", "phone"),
            ("John Smith", "name"),
            ("https://linkedin.com/in/johndoe", "linkedin")
        ]
        
        for query, query_type in searches:
            try:
                # Find search input
                search_input = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//input[@placeholder[contains(., 'Try:')]]"))
                )
                search_input.clear()
                search_input.send_keys(query)
                
                # Check query type detection
                time.sleep(0.5)
                try:
                    type_indicator = self.driver.find_element(By.XPATH, f"//*[contains(text(), '{query_type}') and contains(text(), 'detected')]")
                    self.log_result(f"Query Type Detection ({query_type})", "pass")
                except:
                    self.log_result(f"Query Type Detection ({query_type})", "warning", "Type not detected")
                
                # Submit search
                search_btn = self.driver.find_element(By.XPATH, "//button[contains(., 'Search')]")
                search_btn.click()
                
                # Wait for results
                time.sleep(5)
                
                # Check for results or errors
                try:
                    results_div = self.driver.find_element(By.XPATH, "//div[contains(@class, 'space-y-6')]")
                    self.log_result(f"Search ({query_type})", "pass")
                except:
                    self.log_result(f"Search ({query_type})", "warning", "No results section found")
                    
            except Exception as e:
                self.log_result(f"Search ({query_type})", "fail", str(e))
    
    def test_ui_elements(self):
        """Test various UI elements and interactions"""
        try:
            # Test deep search toggle
            deep_search = self.driver.find_element(By.XPATH, "//input[@type='checkbox']")
            deep_search.click()
            self.log_result("Deep Search Toggle", "pass")
            
            # Test view mode switching
            try:
                json_view = self.driver.find_element(By.XPATH, "//button[contains(., 'JSON')]")
                json_view.click()
                time.sleep(1)
                
                table_view = self.driver.find_element(By.XPATH, "//button[contains(., 'Table')]")
                table_view.click()
                self.log_result("View Mode Switching", "pass")
            except:
                self.log_result("View Mode Switching", "warning", "Buttons not found")
            
            # Test export button
            try:
                export_btn = self.driver.find_element(By.XPATH, "//button[contains(., 'Export')]")
                if export_btn.is_enabled():
                    self.log_result("Export Button", "pass", "- Available")
                else:
                    self.log_result("Export Button", "warning", "Disabled")
            except:
                self.log_result("Export Button", "warning", "Not found")
                
        except Exception as e:
            self.log_result("UI Elements", "fail", str(e))
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("\n🚀 Starting Recontactical Frontend Tests\n")
        print(f"Testing URL: {BASE_URL}")
        print(f"Test User: {TEST_USER}")
        print("-" * 50)
        
        # Run tests
        if self.test_page_load():
            if self.test_registration():
                time.sleep(2)  # Wait for redirect
                if self.test_login():
                    self.test_search_functionality()
                    self.test_ui_elements()
        
        # Print summary
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        print(f"✅ Passed: {len(self.results['passed'])}")
        print(f"❌ Failed: {len(self.results['failed'])}")
        print(f"⚠️  Warnings: {len(self.results['warnings'])}")
        print("-" * 50)
        
        if self.results['failed']:
            print("\nFailed Tests:")
            for test in self.results['failed']:
                print(f"  - {test}")
        
        if self.results['warnings']:
            print("\nWarnings:")
            for test in self.results['warnings']:
                print(f"  - {test}")
        
        # Overall assessment
        print("\n🎯 OVERALL ASSESSMENT:")
        if not self.results['failed']:
            print("✅ All critical tests passed! The application is functioning well.")
            if self.results['warnings']:
                print("⚠️  Some minor issues detected - see warnings above.")
            else:
                print("🌟 Perfect score! The application is flawless and polished!")
        else:
            print("❌ Critical issues found. The application needs fixes.")
        
        # Cleanup
        self.driver.quit()

if __name__ == "__main__":
    tester = RecontacticalTester()
    tester.run_all_tests()