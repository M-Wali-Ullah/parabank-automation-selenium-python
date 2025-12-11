"""
Test Suite: User Registration & Account Creation

This file contains tests for user registration functionality.
Tests verify that users can create new accounts in ParaBank.

TEST STRUCTURE:
- Test class = groups related tests together
- Test method = one test case (must start with "test_")
- Fixtures = provide setup (like browser, test data)
- Assertions = check that things work correctly
"""
# Import pytest - testing framework
import pytest
# Import allure - for beautiful test reports
import allure
# Import RegisterPage - page object for registration page
from pages.register_page import RegisterPage
# Import LoginPage - page object for login page
from pages.login_page import LoginPage
# Import get_logger - to create logger
from utils.logger import get_logger
# Import Config - to save credentials
from config.config import Config

# Create a logger for this file
logger = get_logger(__name__)


# DECORATORS - These add metadata to tests (for organization and reporting)

@allure.epic("User Management")
# @allure.epic = groups tests by major feature area
@allure.feature("User Registration")
# @allure.feature = groups tests by specific feature
@pytest.mark.smoke
# @pytest.mark.smoke = marks this as a smoke test (quick basic check)
@pytest.mark.critical
# @pytest.mark.critical = marks this as critical (important test)
class TestUserRegistration:
    """
    Test class for user registration
    
    This class groups all user registration tests together.
    Test classes should start with "Test" (pytest requirement).
    """
    
    @allure.title("Test 01: Complete User Registration Workflow")
    # @allure.title = sets the test name in Allure reports
    @allure.severity(allure.severity_level.CRITICAL)
    # @allure.severity = marks test importance (CRITICAL, HIGH, MEDIUM, LOW)
    def test_complete_user_registration(self, driver, generate_user_data):
        """
        Test complete user registration with all validations
        
        This test verifies the complete user registration process:
        1. Navigate to registration page
        2. Verify page elements are present
        3. Test form validation (required fields)
        4. Fill and submit registration form
        5. Verify registration success
        
        FIXTURES USED:
        - driver: Provides the browser (automatically from conftest.py)
        - generate_user_data: Provides fake user data (automatically from conftest.py)
        
        When you add fixture names as parameters, pytest automatically:
        1. Runs the fixture function
        2. Gets the return value
        3. Passes it to your test as the parameter
        """
        # Create page objects - these interact with web pages
        # LoginPage = handles login page
        login_page = LoginPage(driver)
        # RegisterPage = handles registration page
        register_page = RegisterPage(driver)
        
        # STEP 1: Navigate to registration page
        # with allure.step = creates a step in Allure report (shows in test report)
        with allure.step("Navigate to ParaBank and Registration page"):
            # Navigate to login page first
            login_page.navigate_to_login()
            # Click Register link to go to registration page
            register_page.navigate_to_register()
        
        # STEP 2: ASSERTION 1 - Title and Button Verification
        # Assertions check that things are correct (if false, test fails)
        with allure.step("Verify page title and register button"):
            # Check that page title is correct (confirms we're on right page)
            assert register_page.verify_page_title("Signing up is easy!")
            # Check that Register button is visible (confirms page loaded)
            assert register_page.verify_register_button_displayed()
        
        # STEP 3: ASSERTION 2 - Mandatory Field Validation
        # Test that form validation works (shows errors for empty required fields)
        with allure.step("Verify mandatory fields are required"):
            # Test that form shows errors without required fields
            # Try to submit form without filling fields
            register_page.click(register_page.REGISTER_BUTTON)
            # Check that error message appears (validation is working)
            assert register_page.verify_error_displayed(), "Mandatory field validation failed"
        
        # STEP 4: FLOW - Main Registration Flow and Save
        # Perform the actual registration
        with allure.step("Fill and submit registration form"):
            # Fill in all form fields with the test data from generate_user_data fixture
            register_page.fill_registration_form(generate_user_data)
            # Submit the registration form
            register_page.submit_registration()
        
        # STEP 5: ASSERTION 3 - Verify Data After Save
        # Check that registration was successful
        with allure.step("Verify registration success and account creation"):
            # After successful registration, user is automatically logged in
            # Verify that success message appears
            assert register_page.verify_registration_success(generate_user_data['username'])
            
            # Save credentials for other tests to use
            # This allows other tests to use the same account (faster than creating new one)
            logger.info(f"Saving credentials for future tests: {generate_user_data['username']}")
            # Save username, password, and full user data to file
            Config.save_temp_credentials({
                'username': generate_user_data['username'],
                'password': generate_user_data['password'],
                'full_data': generate_user_data
            })
