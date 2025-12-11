"""
Bill Payment Page Object

This file implements the Page Object Model (POM) for the Bill Payment page.
The Bill Payment page allows users to pay bills to companies or individuals.
This class contains methods to interact with the bill payment form.
"""
# Import By - used to create locators (ways to find elements)
from selenium.webdriver.common.by import By
# Import BasePage - parent class with common methods (click, enter_text, etc.)
from pages.base_page import BasePage
# Import get_logger - function to create logger for recording actions
from utils.logger import get_logger
# Import allure - library for creating beautiful test reports
import allure

# Create a logger for this file - all log messages from this file will use this logger
logger = get_logger(__name__)


class BillPayPage(BasePage):
    """
    Page object for bill payment
    
    This class represents the Bill Payment page in ParaBank.
    It inherits from BasePage, so it gets all common methods.
    It also has methods specific to bill payment (fill form, submit payment, verify success).
    """
    
    # LOCATORS - These are like addresses that tell Selenium where to find elements
    
    # Locator for the "Bill Pay" link in the navigation menu
    # By.LINK_TEXT means "find link that has this exact text"
    BILL_PAY_LINK = (By.LINK_TEXT, "Bill Pay")
    
    # Locator for the page title (h1 heading with class "title")
    # CSS_SELECTOR means "find h1 element with class 'title'"
    PAGE_TITLE = (By.CSS_SELECTOR, "h1.title")
    
    # PAYEE INFORMATION FIELD LOCATORS - These find input fields for the person/company being paid
    # By.NAME means "find element with name attribute equal to this value"
    
    # Locator for payee name input field (who you're paying)
    PAYEE_NAME_INPUT = (By.NAME, "payee.name")
    # Locator for payee street address input field
    PAYEE_ADDRESS_INPUT = (By.NAME, "payee.address.street")
    # Locator for payee city input field
    PAYEE_CITY_INPUT = (By.NAME, "payee.address.city")
    # Locator for payee state input field
    PAYEE_STATE_INPUT = (By.NAME, "payee.address.state")
    # Locator for payee zip code input field
    PAYEE_ZIP_INPUT = (By.NAME, "payee.address.zipCode")
    # Locator for payee phone number input field
    PAYEE_PHONE_INPUT = (By.NAME, "payee.phoneNumber")
    # Locator for payee account number input field (their bank account number)
    PAYEE_ACCOUNT_INPUT = (By.NAME, "payee.accountNumber")
    # Locator for verify account input field (type account number again to confirm)
    VERIFY_ACCOUNT_INPUT = (By.NAME, "verifyAccount")
    # Locator for payment amount input field (how much money to send)
    AMOUNT_INPUT = (By.NAME, "amount")
    
    # FROM ACCOUNT DROPDOWN LOCATOR
    
    # Locator for the dropdown to select which account to pay from
    # By.NAME means "find element with name attribute equal to 'fromAccountId'"
    FROM_ACCOUNT_DROPDOWN = (By.NAME, "fromAccountId")
    
    # BUTTON LOCATOR
    
    # Locator for the "Send Payment" button (submits the payment)
    # CSS_SELECTOR means "find input element where value attribute equals 'Send Payment'"
    SEND_PAYMENT_BUTTON = (By.CSS_SELECTOR, "input[value='Send Payment']")
    
    # MESSAGE LOCATORS - These find success/error messages
    
    # Locator for success message title (shown after successful payment)
    # CSS_SELECTOR means "find h1.title inside div with id='billpayResult'"
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, "div#billpayResult h1.title")
    # Locator for success message details (contains payment information)
    # CSS_SELECTOR means "find paragraph (p) inside div with id='billpayResult'"
    SUCCESS_DETAILS = (By.CSS_SELECTOR, "div#billpayResult p")
    # Locator for error message (shown if payment fails or validation fails)
    # CSS_SELECTOR means "find span element with class 'error'"
    ERROR_MESSAGE = (By.CSS_SELECTOR, "span.error")
    
    @allure.step("Navigate to bill pay page")
    # @allure.step decorator records this action in the test report
    def navigate_to_bill_pay(self):
        """
        Navigate to bill payment page
        
        This method clicks the "Bill Pay" link to go to the bill payment page.
        It's like clicking a menu item in a real browser.
        """
        # Log that we're navigating to bill pay page
        logger.info("Navigating to bill pay page")
        # Click the Bill Pay link using the locator defined above
        # self.click() comes from BasePage parent class
        self.click(self.BILL_PAY_LINK)
    
    @allure.step("Verify bill pay page title")
    # Records "Verify bill pay page title" in Allure report
    def verify_page_title(self, expected="Bill Payment Service"):
        """
        Verify bill pay page title
        
        This method checks that the page title matches what we expect.
        This confirms we're on the correct page.
        
        Args:
            expected: The title text we expect to see (default: "Bill Payment Service")
        
        Returns:
            True if title matches
        
        Raises:
            AssertionError: If title doesn't match expected value
        """
        # Get the actual title text from the page
        actual_title = self.get_text(self.PAGE_TITLE)
        # Check if expected title is in the actual title
        # If not, raise an error with a helpful message
        assert expected in actual_title, f"Expected '{expected}' but got '{actual_title}'"
        # Log that title was verified
        logger.info(f"Page title verified: {actual_title}")
        # Return True to indicate success
        return True
    
    @allure.step("Verify send payment button is displayed")
    # Records "Verify send payment button is displayed" in Allure report
    def verify_send_payment_button_displayed(self):
        """
        Verify send payment button is visible
        
        This method checks that the Send Payment button is visible on the page.
        This confirms the form is loaded and ready to use.
        
        Returns:
            True if button is displayed
        
        Raises:
            AssertionError: If button is not displayed
        """
        # Check if Send Payment button is displayed (visible on page)
        is_displayed = self.is_displayed(self.SEND_PAYMENT_BUTTON)
        # If not displayed, raise an error
        assert is_displayed, "Send Payment button is not displayed"
        # Log that button is displayed
        logger.info("Send Payment button is displayed")
        # Return True to indicate success
        return True
    
    @allure.step("Verify mandatory fields")
    # Records "Verify mandatory fields" in Allure report
    def verify_mandatory_fields(self):
        """
        Verify required fields show errors when empty
        
        This method tests form validation by trying to submit with empty fields.
        It checks that error messages appear (which means validation is working).
        
        Returns:
            True if error message is displayed (validation is working)
        """
        # Try to submit the form with empty fields by clicking Send Payment button
        self.click(self.SEND_PAYMENT_BUTTON)
        # Check if errors are displayed (wait up to 3 seconds)
        # If errors appear, it means form validation is working correctly
        return self.is_displayed(self.ERROR_MESSAGE, timeout=3)
    
    @allure.step("Fill bill payment form")
    # Records "Fill bill payment form" in Allure report
    def fill_bill_payment_form(self, payee_data):
        """
        Fill all bill payment form fields
        
        This method fills in all the fields in the bill payment form.
        It takes a dictionary (payee_data) that contains all the payment information.
        
        Args:
            payee_data: Dictionary containing payment information with keys:
                - payee_name: Name of person/company being paid
                - address: Street address
                - city: City name
                - state: State abbreviation (e.g., "NY")
                - zip_code: Zip code
                - phone: Phone number
                - account_number: Payee's bank account number
                - amount: Payment amount (as string, e.g., "150.00")
        """
        # Log which payee we're paying
        logger.info(f"Filling bill payment form for: {payee_data['payee_name']}")
        
        # Fill in each field using enter_text() method from BasePage
        # payee_data['payee_name'] gets the value for key 'payee_name' from the dictionary
        self.enter_text(self.PAYEE_NAME_INPUT, payee_data['payee_name'])
        # Enter payment amount
        self.enter_text(self.AMOUNT_INPUT, payee_data['amount'])
        # Enter payee address information
        self.enter_text(self.PAYEE_ADDRESS_INPUT, payee_data['address'])
        self.enter_text(self.PAYEE_CITY_INPUT, payee_data['city'])
        self.enter_text(self.PAYEE_STATE_INPUT, payee_data['state'])
        self.enter_text(self.PAYEE_ZIP_INPUT, payee_data['zip_code'])
        self.enter_text(self.PAYEE_PHONE_INPUT, payee_data['phone'])
        # Enter payee account number
        self.enter_text(self.PAYEE_ACCOUNT_INPUT, payee_data['account_number'])
        # Verify account number (type it again to confirm)
        self.enter_text(self.VERIFY_ACCOUNT_INPUT, payee_data['account_number'])
        
        # Log that form was filled
        logger.info("Bill payment form filled")
    
    @allure.step("Submit bill payment")
    # Records "Submit bill payment" in Allure report
    def submit_bill_payment(self):
        """
        Click send payment button
        
        This method clicks the Send Payment button to submit the bill payment form.
        After clicking, the payment is processed by the bank.
        """
        # Log that we're submitting the payment
        logger.info("Submitting bill payment")
        # Click the Send Payment button
        self.click(self.SEND_PAYMENT_BUTTON)
    
    @allure.step("Verify payment success")
    # Records "Verify payment success" in Allure report
    def verify_payment_success(self, payee_name, amount):
        """
        Verify successful payment
        
        This method checks that the success message appears after payment.
        It also verifies that the payee name and amount are in the success message.
        This confirms the payment was processed correctly.
        
        Args:
            payee_name: Name of the payee (to verify it's in success message)
            amount: Payment amount (to verify it's in success message)
        
        Returns:
            True if payment was successful
        
        Raises:
            AssertionError: If success message doesn't appear or doesn't contain expected info
        """
        # Get the success message text
        success_msg = self.get_text(self.SUCCESS_MESSAGE)
        # Check that "Bill Payment Complete" is in the message
        assert "Bill Payment Complete" in success_msg, f"Payment failed. Message: {success_msg}"
        
        # Get the success details (contains payment information)
        details = self.get_text(self.SUCCESS_DETAILS)
        # Check that payee name is in the details
        assert payee_name in details, f"Payee name '{payee_name}' not found in success message"
        # Check that amount is in the details
        assert amount in details, f"Amount '{amount}' not found in success message"
        
        # Log that payment was successful
        logger.info(f"Payment successful to {payee_name} for ${amount}")
        # Return True to indicate success
        return True
    
    @allure.step("Complete bill payment")
    # Records "Complete bill payment" in Allure report
    def pay_bill(self, payee_data):
        """
        Complete end-to-end bill payment process
        
        This method performs the complete bill payment workflow:
        1. Navigate to bill pay page
        2. Fill in all form fields
        3. Submit the payment
        
        This is a convenience method that combines multiple steps.
        
        Args:
            payee_data: Dictionary containing all payment information
        """
        # Log that we're starting the bill payment process
        logger.info("Starting bill payment process")
        
        # Step 1: Navigate to bill pay page
        self.navigate_to_bill_pay()
        # Step 2: Fill in all the form fields
        self.fill_bill_payment_form(payee_data)
        # Step 3: Submit the payment
        self.submit_bill_payment()
        
        # Log that bill payment process is complete
        logger.info("Bill payment process completed")
