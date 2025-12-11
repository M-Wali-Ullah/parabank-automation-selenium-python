"""
Test helper functions

This file contains helper functions that are used by multiple tests.
Helper functions = reusable code that makes tests simpler and shorter.

Instead of writing the same code in every test, we put it here and reuse it.
"""
# Import datetime - used to create timestamps (for unique usernames)
from datetime import datetime
# Import uuid - used to generate unique IDs (for unique usernames)
import uuid
# Import Faker - library that generates fake data (names, addresses, etc.)
from faker import Faker
# Import get_logger - function to create logger
from utils.logger import get_logger
# Import RegisterPage - page object for registration
from pages.register_page import RegisterPage
# Import LoginPage - page object for login
from pages.login_page import LoginPage
# Import Config - to get default password and save credentials
from config.config import Config

# Create a logger for this file
logger = get_logger(__name__)
# Create a Faker instance - used to generate fake data
fake = Faker()


def register_and_login_user(driver, user_data=None):
    """
    Helper function to register a new user and ensure they are logged in
    
    This function does the complete user registration and login process.
    It's useful when multiple tests need a logged-in user.
    If no user_data is provided, it generates random data automatically.
    
    Args:
        driver: The WebDriver instance (browser) to use
        user_data: Dictionary with user information (optional)
                  If None, generates random data using Faker
    
    Returns:
        Dictionary containing credentials:
            - username: The registered username
            - password: The password used
            - full_data: Complete user information dictionary
    """
    # Check if user_data was provided
    if user_data is None:
        # No user data provided, so generate random data
        
        # Create timestamp string (e.g., "20231208143022")
        # strftime formats the current date/time as a string
        # %Y = year, %m = month, %d = day, %H = hour, %M = minute, %S = second, %f = microseconds
        # [:-3] = remove last 3 characters (keep only milliseconds, not microseconds)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]
        
        # Generate a unique ID (6 characters of random hex)
        # uuid.uuid4() creates a random UUID, .hex converts to hex string, [:6] takes first 6 chars
        unique_suffix = uuid.uuid4().hex[:6]
        
        # Create unique username by combining "robo_" with unique suffix
        username = f"robo_{unique_suffix}"
        
        # Create user_data dictionary with fake data
        user_data = {
            # fake.first_name() generates a random first name (e.g., "John")
            'first_name': fake.first_name(),
            # fake.last_name() generates a random last name (e.g., "Smith")
            'last_name': fake.last_name(),
            # fake.street_address() generates a random street address
            'address': fake.street_address(),
            # fake.city() generates a random city name
            'city': fake.city(),
            # fake.state_abbr() generates a random US state abbreviation (e.g., "NY")
            'state': fake.state_abbr(),
            # fake.zipcode() generates a random zip code
            'zip_code': fake.zipcode(),
            # fake.numerify() generates numbers in the pattern ###-###-#### (phone format)
            'phone': fake.numerify(text='###-###-####'),
            # fake.ssn() generates a random Social Security Number
            'ssn': fake.ssn(),
            # Use the unique username we created
            'username': username,
            # Use default password from Config
            'password': Config.DEFAULT_PASSWORD
        }
    
    # Create page objects - these are classes that interact with web pages
    # RegisterPage = handles registration form
    register_page = RegisterPage(driver)
    # LoginPage = handles login form
    login_page = LoginPage(driver)
    
    # STEP 1: Navigate and register
    # Navigate to registration page
    register_page.navigate_to_register()
    # Fill in all the registration form fields
    register_page.fill_registration_form(user_data)
    # Submit the registration form
    register_page.submit_registration()
    
    # STEP 2: Verify registration success
    # Check that registration was successful (success message appears)
    register_page.verify_registration_success(user_data['username'])
    
    # STEP 3: Save credentials for use in subsequent tests
    # Create credentials dictionary with just the important info
    credentials = {
        # Save the username
        'username': user_data['username'],
        # Save the password
        'password': user_data['password'],
        # Save all user data (in case tests need it)
        'full_data': user_data
    }
    # Save credentials to file so other tests can use them
    Config.save_temp_credentials(credentials)
    
    # Log that we registered and saved credentials
    logger.info(f"Registered and saved credentials for test user: {user_data['username']}")
    # Return credentials so caller can use them
    return credentials
