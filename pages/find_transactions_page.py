"""
Find Transactions Page Object

This file implements the Page Object Model (POM) for the Find Transactions page.
The Find Transactions page allows users to search for past transactions.
This class contains methods to interact with the transaction search form.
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


class FindTransactionsPage(BasePage):
    """
    Page object for finding transactions
    
    This class represents the Find Transactions page in ParaBank.
    It inherits from BasePage, so it has all common methods.
    It also has methods specific to finding transactions (search by amount, date, etc.).
    """
    
    # LOCATORS - These tell Selenium where to find elements on the find transactions page
    
    # Locator for the "Find Transactions" link in the navigation menu
    # By.LINK_TEXT means "find link that has this exact text"
    FIND_TRANSACTIONS_LINK = (By.LINK_TEXT, "Find Transactions")
    
    # Locator for the amount input field (search for transactions by amount)
    # By.ID means "find element with id attribute equal to 'amount'"
    AMOUNT_INPUT = (By.ID, "amount")
    
    @allure.step("Navigate to find transactions page")
    # Records "Navigate to find transactions page" in Allure report
    def navigate_to_find_transactions(self):
        """
        Navigate to find transactions page
        
        This method clicks the "Find Transactions" link to go to the search page.
        It also waits for the amount input field to be visible to confirm page loaded.
        """
        # Log that we're navigating to find transactions page
        logger.info("Navigating to find transactions page")
        # Click the Find Transactions link
        self.click(self.FIND_TRANSACTIONS_LINK)
        # Wait for amount input field to be visible (confirms page loaded)
        self.wait_for_visibility(self.AMOUNT_INPUT)
