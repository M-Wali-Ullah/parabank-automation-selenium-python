"""
Find Transactions Page Object
"""
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from utils.logger import get_logger
import allure

logger = get_logger(__name__)


class FindTransactionsPage(BasePage):
    """Page object for finding transactions"""
    
    # Locators
    FIND_TRANSACTIONS_LINK = (By.LINK_TEXT, "Find Transactions")
    AMOUNT_INPUT = (By.ID, "amount")
    
    @allure.step("Navigate to find transactions page")
    def navigate_to_find_transactions(self):
        """Navigate to find transactions page"""
        logger.info("Navigating to find transactions page")
        self.click(self.FIND_TRANSACTIONS_LINK)
        self.wait_for_visibility(self.AMOUNT_INPUT)