"""
Open New Account Page Object

This file implements the Page Object Model (POM) for the Open New Account page.
The Open New Account page allows users to create new bank accounts (checking or savings).
This class contains methods to interact with the account creation form.
"""
# Import By - used to create locators (ways to find elements)
from selenium.webdriver.common.by import By
# Import BasePage - parent class with common methods
from pages.base_page import BasePage
# Import get_logger - function to create logger
from utils.logger import get_logger
# Import allure - library for test reports
import allure

# Create a logger for this file
logger = get_logger(__name__)


class OpenAccountPage(BasePage):
    """
    Page object for opening new account
    
    This class represents the Open New Account page in ParaBank.
    It inherits from BasePage, so it has all common methods.
    It also has methods specific to opening accounts (select type, submit, verify success).
    """
    
    # LOCATORS - These tell Selenium where to find elements on the open account page
    
    # Locator for the "Open New Account" link in the navigation menu
    # By.LINK_TEXT means "find link that has this exact text"
    OPEN_ACCOUNT_LINK = (By.LINK_TEXT, "Open New Account")
    
    # Locator for the page title (h1 heading with class "title")
    # CSS_SELECTOR means "find h1 element with class 'title'"
    PAGE_TITLE = (By.CSS_SELECTOR, "h1.title")
    
    # Locator for account type dropdown (choose CHECKING or SAVINGS)
    # By.ID means "find element with id attribute equal to 'type'"
    ACCOUNT_TYPE_DROPDOWN = (By.ID, "type")
    
    # Locator for "from account" dropdown (which existing account to transfer initial funds from)
    # By.ID means "find element with id attribute equal to 'fromAccountId'"
    FROM_ACCOUNT_DROPDOWN = (By.ID, "fromAccountId")
    
    # Locator for the "Open New Account" button (submits the form)
    # CSS_SELECTOR means "find input element where value attribute equals 'Open New Account'"
    OPEN_ACCOUNT_BUTTON = (By.CSS_SELECTOR, "input[value='Open New Account']")
    
    # Locator for success message (shown after account is created)
    # CSS_SELECTOR means "find h1.title inside div with id='openAccountResult'"
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, "div#openAccountResult h1.title")
    
    # Locator for new account number (the account number of the newly created account)
    # By.ID means "find element with id attribute equal to 'newAccountId'"
    NEW_ACCOUNT_NUMBER = (By.ID, "newAccountId")
    
    @allure.step("Navigate to open new account page")
    # Records "Navigate to open new account page" in Allure report
    def navigate_to_open_account(self):
        """
        Navigate to open new account page
        
        This method clicks the "Open New Account" link to go to the account creation page.
        """
        # Log that we're navigating to open account page
        logger.info("Navigating to open new account page")
        # Click the Open New Account link
        self.click(self.OPEN_ACCOUNT_LINK)
    
    @allure.step("Verify open account page title")
    # Records "Verify open account page title" in Allure report
    def verify_page_title(self, expected="Open New Account"):
        """
        Verify open account page title
        
        This method checks that the page title matches what we expect.
        This confirms we're on the correct page.
        
        Args:
            expected: The title text we expect to see (default: "Open New Account")
        
        Returns:
            True if title matches
        
        Raises:
            AssertionError: If title doesn't match expected value
        """
        # Get the actual title text from the page
        actual_title = self.get_text(self.PAGE_TITLE)
        # Check if expected title is in the actual title
        assert expected in actual_title, f"Expected '{expected}' but got '{actual_title}'"
        # Log that title was verified
        logger.info(f"Page title verified: {actual_title}")
        # Return True to indicate success
        return True
    
    @allure.step("Verify open account button is displayed")
    # Records "Verify open account button is displayed" in Allure report
    def verify_open_account_button_displayed(self):
        """
        Verify open account button is visible
        
        This method checks that the Open Account button is visible on the page.
        This confirms the form is loaded and ready to use.
        
        Returns:
            True if button is displayed
        
        Raises:
            AssertionError: If button is not displayed
        """
        # Check if Open Account button is displayed
        is_displayed = self.is_displayed(self.OPEN_ACCOUNT_BUTTON)
        # If not displayed, raise an error
        assert is_displayed, "Open Account button is not displayed"
        # Log that button is displayed
        logger.info("Open Account button is displayed")
        # Return True to indicate success
        return True
    
    @allure.step("Select account type: {account_type}")
    # Records "Select account type: [account_type]" in Allure report
    def select_account_type(self, account_type="SAVINGS"):
        """
        Select account type from dropdown
        
        This method selects the type of account to create (CHECKING or SAVINGS).
        
        Args:
            account_type: Type of account to create (default: "SAVINGS")
                          Can be "SAVINGS" or "CHECKING"
        """
        # Log which account type we're selecting
        logger.info(f"Selecting account type: {account_type}")
        # Use select_dropdown_by_text() from BasePage to select the option
        self.select_dropdown_by_text(self.ACCOUNT_TYPE_DROPDOWN, account_type)
    
    @allure.step("Open new account")
    # Records "Open new account" in Allure report
    def open_new_account(self, account_type="SAVINGS"):
        """
        Open a new account
        
        This method performs the complete account creation process:
        1. Waits for form to be ready
        2. Selects account type (with retry logic)
        3. Clicks Open Account button (with multiple fallback strategies)
        
        This method has robust error handling and retry logic to handle tricky web pages.
        
        Args:
            account_type: Type of account to create (default: "SAVINGS")
        
        Raises:
            Exception: If account creation fails after all retry attempts
        """
        # Log which account type we're creating
        logger.info(f"Opening new {account_type} account")
        
        try:
            # STEP 1: Wait for form to be fully loaded and interactive
            # Wait for account type dropdown to be visible
            self.wait_for_visibility(self.ACCOUNT_TYPE_DROPDOWN)
            # Wait for from account dropdown to be visible
            self.wait_for_visibility(self.FROM_ACCOUNT_DROPDOWN)
            # Wait for Open Account button to be clickable
            self.wait_for_clickable(self.OPEN_ACCOUNT_BUTTON)
            
            # STEP 2: Try to select account type with retries
            # Sometimes dropdowns need multiple attempts to work
            max_retries = 3
            # Loop up to 3 times
            for attempt in range(max_retries):
                try:
                    # Try to select the account type
                    self.select_account_type(account_type)
                    # If successful, log and break out of retry loop
                    logger.info(f"Account type selected: {account_type}")
                    break
                except Exception as e:
                    # If this is the last attempt, raise the error
                    if attempt == max_retries - 1:
                        raise
                    # Otherwise, log warning and wait before retrying
                    logger.warning(f"Attempt {attempt + 1} failed to select account type: {e}")
                    # Wait 1 second before retrying
                    self.driver.implicitly_wait(1)
            
            # STEP 3: Additional verification that account type was selected
            # Get the value attribute of the dropdown to confirm selection
            selected_type = self.get_attribute(self.ACCOUNT_TYPE_DROPDOWN, "value")
            # Log what was actually selected
            logger.info(f"Verified selected account type: {selected_type}")
            
            # STEP 4: Enhanced button click with multiple approaches
            # Sometimes buttons are hard to click, so we try multiple methods
            
            # Wait and scroll the button into view first
            button = self.wait_for_clickable(self.OPEN_ACCOUNT_BUTTON)
            # Use JavaScript to scroll button into view (makes it visible)
            self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
            # Wait 1 second after scrolling
            self.driver.implicitly_wait(1)
            
            # Try standard click first (normal Selenium click)
            try:
                button.click()
                logger.info("Standard click succeeded")
            except Exception as click_e:
                # If standard click fails, try ActionChains (simulates mouse movement)
                logger.warning(f"Standard click failed: {click_e}, trying alternatives")
                
                # Try moving to element first, then clicking
                try:
                    # Import ActionChains - simulates mouse movements
                    from selenium.webdriver.common.action_chains import ActionChains
                    # Move mouse to button, then click
                    ActionChains(self.driver).move_to_element(button).click().perform()
                    logger.info("ActionChains click succeeded")
                except Exception as action_e:
                    # If ActionChains fails, try JavaScript click (final fallback)
                    logger.warning(f"ActionChains click failed: {action_e}, trying JS click")
                    
                    # Final fallback to JS click (directly calls click via JavaScript)
                    self.driver.execute_script("arguments[0].click();", button)
                    logger.info("JS click executed")
            
            # Log that we submitted the account creation
            logger.info("New account creation submitted")
            
        except Exception as e:
            # If anything goes wrong, log error, take screenshot, and raise exception
            logger.error(f"Failed to open new account: {e}")
            # Take screenshot for debugging (saved to reports/screenshots/)
            self.take_screenshot("open_account_failure")
            # Re-raise the exception so test knows it failed
            raise
    
    @allure.step("Verify account creation success")
    # Records "Verify account creation success" in Allure report
    def verify_account_creation_success(self):
        """
        Verify new account was created successfully
        
        This method checks that the success message appears after account creation.
        It also gets and returns the new account number.
        
        Returns:
            String containing the new account number
        
        Raises:
            AssertionError: If success message doesn't appear or account number not found
        """
        # Wait for success message with longer timeout (20 seconds)
        # Account creation involves backend processing, so it may take longer
        self.wait_for_visibility(self.SUCCESS_MESSAGE, timeout=20)
        # Get the success message text
        success_msg = self.get_text(self.SUCCESS_MESSAGE)
        # Log what message we found
        logger.info(f"Found success message: {success_msg}")
        # Check that "Account Opened!" is in the message
        assert "Account Opened!" in success_msg, f"Account creation failed. Message: {success_msg}"
        
        # Wait for the new account number to be displayed
        self.wait_for_visibility(self.NEW_ACCOUNT_NUMBER)
        # Get the account number text
        new_account_number = self.get_text(self.NEW_ACCOUNT_NUMBER)
        # Log the new account number
        logger.info(f"New account created: {new_account_number}")
        # Return the account number (tests can use this to verify account exists)
        return new_account_number
