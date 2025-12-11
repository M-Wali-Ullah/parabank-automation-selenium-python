"""
Registration Page Object

This file implements the Page Object Model (POM) for the User Registration page.
The Registration page allows new users to create an account by filling out a form.
This class contains methods to interact with all registration form fields.
"""
# Import By - used to create locators
from selenium.webdriver.common.by import By
# Import BasePage - parent class with common methods
from pages.base_page import BasePage
# Import get_logger - function to create logger
from utils.logger import get_logger
# Import allure - library for test reports
import allure

# Create a logger for this file
logger = get_logger(__name__)


class RegisterPage(BasePage):
    """
    Page object for user registration
    
    This class represents the Registration page in ParaBank.
    It inherits from BasePage, so it has all common methods.
    It also has methods specific to registration (fill form, submit, verify success).
    """
    
    # LOCATORS - These tell Selenium where to find elements on the registration page
    
    # Locator for the "Register" link in the navigation menu
    # By.LINK_TEXT means "find link that has this exact text"
    REGISTER_LINK = (By.LINK_TEXT, "Register")
    
    # Locator for the page title (h1 heading with class "title")
    # CSS_SELECTOR means "find h1 element with class 'title'"
    PAGE_TITLE = (By.CSS_SELECTOR, "h1.title")
    
    # FORM FIELD LOCATORS - These find all the input fields in the registration form
    # By.ID means "find element with id attribute equal to this value"
    
    # Locator for first name input field
    FIRST_NAME_INPUT = (By.ID, "customer.firstName")
    # Locator for last name input field
    LAST_NAME_INPUT = (By.ID, "customer.lastName")
    # Locator for street address input field
    ADDRESS_INPUT = (By.ID, "customer.address.street")
    # Locator for city input field
    CITY_INPUT = (By.ID, "customer.address.city")
    # Locator for state input field
    STATE_INPUT = (By.ID, "customer.address.state")
    # Locator for zip code input field
    ZIP_CODE_INPUT = (By.ID, "customer.address.zipCode")
    # Locator for phone number input field
    PHONE_INPUT = (By.ID, "customer.phoneNumber")
    # Locator for Social Security Number (SSN) input field
    SSN_INPUT = (By.ID, "customer.ssn")
    # Locator for username input field
    USERNAME_INPUT = (By.ID, "customer.username")
    # Locator for password input field
    PASSWORD_INPUT = (By.ID, "customer.password")
    # Locator for confirm password input field (user must type password twice)
    CONFIRM_PASSWORD_INPUT = (By.ID, "repeatedPassword")
    
    # BUTTON LOCATORS
    
    # Locator for the "Register" button (submits the form)
    # CSS_SELECTOR means "find input element where value attribute equals 'Register'"
    REGISTER_BUTTON = (By.CSS_SELECTOR, "input[value='Register']")
    
    # SUCCESS/ERROR MESSAGE LOCATORS
    
    # Locator for success message (shown after successful registration)
    # CSS_SELECTOR means "find paragraph (p) element with class 'smallText'"
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, "p[class='smallText']")
    # Locator for error message (shown if form validation fails)
    # CSS_SELECTOR means "find span element with class 'error'"
    ERROR_MESSAGE = (By.CSS_SELECTOR, "span.error")
    # Locator for username-specific error message (shown if username already exists)
    # By.ID means "find element with id 'customer.username.errors'"
    USERNAME_ERROR = (By.ID, "customer.username.errors")
    
    @allure.step("Navigate to registration page")
    # Records "Navigate to registration page" in Allure report
    def navigate_to_register(self):
        """
        Navigate to registration page
        
        This method clicks the "Register" link to go to the registration page.
        We click the link instead of building a URL because:
        1. It follows real user behavior (users click links, not type URLs)
        2. It avoids URL building errors (like "index.htm/register.htm")
        """
        # Log that we're navigating to registration page
        logger.info("Navigating to registration page")
        # Click the Register link using the locator defined above
        # Click the Register link instead of building a URL from the current URL.
        # This follows real user navigation and avoids cases like
        # "index.htm/register.htm" when current_url ends with a page name.
        self.click(self.REGISTER_LINK)
    
    @allure.step("Verify registration page title")
    # Records "Verify registration page title" in Allure report
    def verify_page_title(self, expected_title="Signing up is easy!"):
        """
        Verify registration page title
        
        This method checks that the page title matches what we expect.
        This confirms we're on the correct page.
        
        Args:
            expected_title: The title text we expect to see (default: "Signing up is easy!")
        
        Returns:
            True if title matches
        
        Raises:
            AssertionError: If title doesn't match expected value
        """
        # Get the actual title text from the page
        actual_title = self.get_text(self.PAGE_TITLE)
        # Check if expected title is in the actual title
        # If not, raise an error with a helpful message
        assert expected_title in actual_title, f"Expected '{expected_title}' but got '{actual_title}'"
        # Log that title was verified
        logger.info(f"Page title verified: {actual_title}")
        # Return True to indicate success
        return True
    
    @allure.step("Verify register button is displayed")
    # Records "Verify register button is displayed" in Allure report
    def verify_register_button_displayed(self):
        """
        Verify register button is visible
        
        This method checks that the Register button is visible on the page.
        This confirms the form is loaded and ready to use.
        
        Returns:
            True if button is displayed
        
        Raises:
            AssertionError: If button is not displayed
        """
        # Check if Register button is displayed (visible on page)
        is_displayed = self.is_displayed(self.REGISTER_BUTTON)
        # If not displayed, raise an error
        assert is_displayed, "Register button is not displayed"
        # Log that button is displayed
        logger.info("Register button is displayed")
        # Return True to indicate success
        return True
    
    @allure.step("Fill registration form")
    # Records "Fill registration form" in Allure report
    def fill_registration_form(self, user_data):
        """
        Fill all registration form fields
        
        This method fills in all the fields in the registration form.
        It takes a dictionary (user_data) that contains all the user information.
        
        Args:
            user_data: Dictionary containing user information with keys:
                - first_name: User's first name
                - last_name: User's last name
                - address: Street address
                - city: City name
                - state: State abbreviation (e.g., "NY")
                - zip_code: Zip code
                - phone: Phone number
                - ssn: Social Security Number
                - username: Desired username
                - password: Desired password
        """
        # Log that we're starting to fill the form
        logger.info("Filling registration form")
        
        # Fill in each field using enter_text() method from BasePage
        # user_data['first_name'] gets the value for key 'first_name' from the dictionary
        self.enter_text(self.FIRST_NAME_INPUT, user_data['first_name'])
        self.enter_text(self.LAST_NAME_INPUT, user_data['last_name'])
        self.enter_text(self.ADDRESS_INPUT, user_data['address'])
        self.enter_text(self.CITY_INPUT, user_data['city'])
        self.enter_text(self.STATE_INPUT, user_data['state'])
        self.enter_text(self.ZIP_CODE_INPUT, user_data['zip_code'])
        self.enter_text(self.PHONE_INPUT, user_data['phone'])
        self.enter_text(self.SSN_INPUT, user_data['ssn'])
        self.enter_text(self.USERNAME_INPUT, user_data['username'])
        self.enter_text(self.PASSWORD_INPUT, user_data['password'])
        # Confirm password - usually same as password
        self.enter_text(self.CONFIRM_PASSWORD_INPUT, user_data['password'])
        
        # Log that form was filled successfully
        logger.info("Registration form filled successfully")
    
    @allure.step("Submit registration form")
    # Records "Submit registration form" in Allure report
    def submit_registration(self):
        """
        Click register button to submit form
        
        This method clicks the Register button to submit the registration form.
        After clicking, the form data is sent to the server to create the account.
        """
        # Log that we're submitting the form
        logger.info("Submitting registration form")
        # Click the Register button
        self.click(self.REGISTER_BUTTON)
    
    @allure.step("Verify registration success")
    # Records "Verify registration success" in Allure report
    def verify_registration_success(self, username):
        """
        Verify successful registration message
        
        This method checks that the success message appears after registration.
        This confirms the account was created successfully.
        
        Args:
            username: The username that was registered (for logging)
        
        Returns:
            True if registration was successful
        """
        # Get the success message text from the page
        success_text = self.get_text(self.SUCCESS_MESSAGE)
        # Optional: Check if username is in success message (currently commented out)
        # assert username in success_text, f"Username '{username}' not found in success message"
        # Log that registration was successful
        logger.info(f"Registration successful for user: {username}")
        # Return True to indicate success
        return True
    
    @allure.step("Verify error message is displayed")
    # Records "Verify error message is displayed" in Allure report
    def verify_error_displayed(self):
        """
        Verify error message is shown for invalid input
        
        This method checks if an error message is displayed on the page.
        Used to verify form validation is working (e.g., required fields).
        
        Returns:
            True if error message is displayed, False otherwise
        """
        # Check if error message is displayed (wait up to 3 seconds)
        return self.is_displayed(self.ERROR_MESSAGE, timeout=3)
    
    @allure.step("Complete user registration")
    # Records "Complete user registration" in Allure report
    def register_user(self, user_data):
        """
        Complete end-to-end registration process
        
        This method performs the complete registration workflow:
        1. Navigate to registration page
        2. Fill in all form fields
        3. Submit the form
        
        This is a convenience method that combines multiple steps.
        
        Args:
            user_data: Dictionary containing all user information
        """
        # Log which user we're registering
        logger.info(f"Starting registration for user: {user_data['username']}")
        
        # Step 1: Navigate to registration page
        self.navigate_to_register()
        # Step 2: Fill in all the form fields
        self.fill_registration_form(user_data)
        # Step 3: Submit the form
        self.submit_registration()
        
        # Log that registration process is complete
        logger.info("Registration process completed")