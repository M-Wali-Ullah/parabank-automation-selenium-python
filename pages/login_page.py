"""
Login Page Object

This file implements the Page Object Model (POM) for the Login page.
The Login page allows users to enter username and password to access their account.
This class contains methods to interact with the login form.
"""
# Import By - used to create locators (ways to find elements)
from selenium.webdriver.common.by import By
# Import BasePage - parent class with common methods
from pages.base_page import BasePage
# Import Config - contains project settings like BASE_URL
from config.config import Config
# Import get_logger - function to create logger
from utils.logger import get_logger
# Import allure - library for test reports
import allure

# Create a logger for this file
logger = get_logger(__name__)


class LoginPage(BasePage):
    """
    Page object for login functionality
    
    This class represents the Login page in ParaBank.
    It inherits from BasePage, so it has all common methods.
    It also has methods specific to logging in (enter username, password, click login).
    """
    
    # LOCATORS - These tell Selenium where to find elements on the login page
    
    # Note: Login form uses name="username" and name="password" 
    # while registration form uses "customer.*" (like "customer.username")
    
    # Locator for the username input field
    # By.NAME means "find element with name attribute equal to 'username'"
    USERNAME_INPUT = (By.NAME, "username")
    
    # Locator for the password input field
    # By.NAME means "find element with name attribute equal to 'password'"
    PASSWORD_INPUT = (By.NAME, "password")
    
    # Locator for the "Log In" button
    # CSS_SELECTOR means "find input element where value attribute equals 'Log In'"
    LOGIN_BUTTON = (By.CSS_SELECTOR, "input[value='Log In']")
    
    # Locator for the "Log Out" link (appears after successful login)
    # By.LINK_TEXT means "find link that has this exact text"
    LOGOUT_LINK = (By.LINK_TEXT, "Log Out")
    
    # Locator for the welcome message (appears after successful login)
    # CSS_SELECTOR means "find paragraph (p) element with class 'smallText'"
    WELCOME_MESSAGE = (By.CSS_SELECTOR, "p.smallText")
    
    @allure.step("Navigate to login page")
    # Records "Navigate to login page" in Allure report
    def navigate_to_login(self):
        """
        Navigate to login page
        
        This method opens the ParaBank login page in the browser.
        It uses the BASE_URL from Config and adds "/index.htm" to get the full URL.
        """
        # Log that we're navigating to login page
        logger.info("Navigating to login page")
        # Navigate to the login page URL
        # Config.BASE_URL is the base website address (e.g., "https://parabank.parasoft.com/parabank")
        # f"{Config.BASE_URL}/index.htm" combines base URL with the login page path
        self.navigate_to(f"{Config.BASE_URL}/index.htm")
    
    @allure.step("Login with username: {username}")
    # Records "Login with username: [username]" in Allure report
    def login(self, username, password):
        """
        Perform login
        
        This method performs the complete login action:
        1. Enters username into username field
        2. Enters password into password field
        3. Clicks the Login button
        
        Args:
            username: The username to log in with (string)
            password: The password to log in with (string)
        """
        # Log which user we're logging in as
        logger.info(f"Logging in as: {username}")
        
        # Enter username into the username input field
        # self.enter_text() comes from BasePage parent class
        self.enter_text(self.USERNAME_INPUT, username)
        # Enter password into the password input field
        self.enter_text(self.PASSWORD_INPUT, password)
        # Click the Login button to submit the form
        self.click(self.LOGIN_BUTTON)
        
        # Log that we submitted the login form
        logger.info("Login submitted")
    
    @allure.step("Verify login success")
    # Records "Verify login success" in Allure report
    def verify_login_success(self):
        """
        Verify successful login by checking welcome message
        
        After logging in, ParaBank shows a welcome message.
        This method checks if that message is visible to confirm login worked.
        
        Returns:
            True if login was successful
        
        Raises:
            AssertionError: If welcome message is not found (login failed)
        """
        # Check if welcome message is displayed (visible on page)
        # timeout=10 means wait up to 10 seconds for the message to appear
        is_logged_in = self.is_displayed(self.WELCOME_MESSAGE, timeout=10)
        # Assert statement: if is_logged_in is False, raise an error with this message
        # assert is like "make sure this is true, otherwise stop and show error"
        assert is_logged_in, "Login failed - welcome message not displayed"
        # Log that login was successful
        logger.info("Login successful")
        # Return True to indicate success
        return True
