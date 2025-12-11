"""
Accounts Overview Page Object

This file implements the Page Object Model (POM) for the Accounts Overview page.
The Accounts Overview page shows all bank accounts for a logged-in user.
This class contains methods to interact with elements on this specific page.
"""
# Import By - used to create locators (ways to find elements on page)
from selenium.webdriver.common.by import By
# Import BasePage - our parent class that has common methods (click, enter_text, etc.)
from pages.base_page import BasePage
# Import get_logger - function to create logger for recording actions
from utils.logger import get_logger
# Import allure - library for creating test reports
import allure

# Create a logger for this file - all log messages from this file will use this logger
logger = get_logger(__name__)


class AccountsOverviewPage(BasePage):
    """
    Page object for accounts overview
    
    This class represents the Accounts Overview page in ParaBank.
    It inherits from BasePage, so it gets all the common methods (click, find_element, etc.).
    It also has its own methods specific to the Accounts Overview page.
    """
    
    # LOCATORS - These are like addresses that tell Selenium where to find elements
    # Locators are stored as class variables (shared by all instances)
    
    # Locator for the "Accounts Overview" link in the navigation menu
    # By.LINK_TEXT means "find link that has this exact text"
    ACCOUNTS_OVERVIEW_LINK = (By.LINK_TEXT, "Accounts Overview")
    
    # Locator for the page title (h1 heading with class "title")
    # CSS_SELECTOR means "use CSS selector syntax to find element"
    PAGE_TITLE = (By.CSS_SELECTOR, "h1.title")
    
    # Locator for all account numbers in the accounts table
    # "#accountTable" = element with id="accountTable"
    # "tbody tr td:first-child a" = first cell in each row, find the link inside
    ACCOUNT_NUMBERS = (By.CSS_SELECTOR, "#accountTable tbody tr td:first-child a")
    
    # Locator for all account balances in the accounts table
    # "td:nth-child(2)" = second column (cell) in each row
    ACCOUNT_BALANCES = (By.CSS_SELECTOR, "#accountTable tbody tr td:nth-child(2)")
    
    @allure.step("Navigate to accounts overview")
    # @allure.step decorator records this action in the test report
    def navigate_to_accounts_overview(self):
        """
        Navigate to accounts overview page
        
        This method clicks the "Accounts Overview" link to go to the accounts page.
        It's like clicking a menu item in a real browser.
        """
        # Log that we're navigating to accounts overview
        logger.info("Navigating to accounts overview")
        # Click the Accounts Overview link using the locator defined above
        # self.click() comes from BasePage parent class
        self.click(self.ACCOUNTS_OVERVIEW_LINK)
    
    @allure.step("Get account numbers")
    # Records "Get account numbers" in Allure report
    def get_account_numbers(self):
        """
        Get list of all account numbers
        
        This method finds all account numbers displayed on the page and returns them as a list.
        Useful when you need to know how many accounts a user has.
        
        Returns:
            List of strings, each string is an account number
        """
        # Find all elements matching the ACCOUNT_NUMBERS locator
        # find_elements (plural) returns a list of all matching elements
        elements = self.find_elements(self.ACCOUNT_NUMBERS)
        # List comprehension: create a list by getting .text from each element
        # [elem.text for elem in elements] means "for each element, get its text"
        account_numbers = [elem.text for elem in elements]
        # Log how many accounts we found
        logger.info(f"Found {len(account_numbers)} accounts")
        # Return the list of account numbers
        return account_numbers
    
    @allure.step("Get account balance for account: {account_number}")
    # Records "Get account balance for account: [account_number]" in Allure report
    def get_account_balance(self, account_number):
        """
        Get balance for specific account
        
        This method finds the balance for a specific account number.
        It searches through the accounts table to find the matching account.
        
        Args:
            account_number: The account number to find balance for (as string)
        
        Returns:
            String containing the account balance (e.g., "$1,234.56")
        
        Raises:
            ValueError: If the account number is not found on the page
        """
        # Find all account number elements
        account_numbers = self.find_elements(self.ACCOUNT_NUMBERS)
        # Find all balance elements (they should be in the same order as account numbers)
        balances = self.find_elements(self.ACCOUNT_BALANCES)
        
        # Loop through account numbers to find the matching one
        # enumerate() gives us both the index (idx) and the element (acc_elem)
        for idx, acc_elem in enumerate(account_numbers):
            # Check if this account number matches what we're looking for
            if acc_elem.text == account_number:
                # Found it! Get the balance at the same index (same row in table)
                balance = balances[idx].text
                # Log the balance we found
                logger.info(f"Balance for account {account_number}: {balance}")
                # Return the balance
                return balance
        
        # If we get here, we didn't find the account number
        # Raise an error to tell the test that account wasn't found
        raise ValueError(f"Account {account_number} not found")