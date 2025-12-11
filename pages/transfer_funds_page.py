"""
Transfer Funds Page Object

This file implements the Page Object Model (POM) for the Transfer Funds page.
The Transfer Funds page allows users to transfer money between their bank accounts.
This class contains methods to interact with the fund transfer form.
"""
# Import By - used to create locators (ways to find elements)
from selenium.webdriver.common.by import By
# Import BasePage - parent class with common methods
from pages.base_page import BasePage
# Import get_logger - function to create logger
from utils.logger import get_logger
# Import Config - contains project settings
from config.config import Config
# Import allure - library for test reports
import allure

# Create a logger for this file
logger = get_logger(__name__)


class TransferFundsPage(BasePage):
    """
    Page object for fund transfer
    
    This class represents the Transfer Funds page in ParaBank.
    It inherits from BasePage, so it has all common methods.
    It also has methods specific to transferring funds (enter amount, select accounts, submit).
    """
    
    # LOCATORS - These tell Selenium where to find elements on the transfer funds page
    
    # Locator for the "Transfer Funds" link in the navigation menu
    # By.LINK_TEXT means "find link that has this exact text"
    TRANSFER_FUNDS_LINK = (By.LINK_TEXT, "Transfer Funds")
    
    # Locator for the page title (h1 heading with class "title")
    # CSS_SELECTOR means "find h1 element with class 'title'"
    PAGE_TITLE = (By.CSS_SELECTOR, "h1.title")
    
    # Locator for amount input field (how much money to transfer)
    # By.ID means "find element with id attribute equal to 'amount'"
    AMOUNT_INPUT = (By.ID, "amount")
    
    # Locator for "from account" dropdown (which account to transfer money FROM)
    # By.ID means "find element with id attribute equal to 'fromAccountId'"
    FROM_ACCOUNT_DROPDOWN = (By.ID, "fromAccountId")
    
    # Locator for "to account" dropdown (which account to transfer money TO)
    # By.ID means "find element with id attribute equal to 'toAccountId'"
    TO_ACCOUNT_DROPDOWN = (By.ID, "toAccountId")
    
    # Locator for the "Transfer" button (submits the transfer)
    # CSS_SELECTOR means "find input element where value attribute equals 'Transfer'"
    TRANSFER_BUTTON = (By.CSS_SELECTOR, "input[value='Transfer']")
    
    # Locator for success message (shown after successful transfer)
    # CSS_SELECTOR means "find h1.title inside div with id='showResult'"
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, "div#showResult h1.title")
    
    @allure.step("Navigate to transfer funds page")
    # Records "Navigate to transfer funds page" in Allure report
    def navigate_to_transfer_funds(self):
        """
        Navigate to transfer funds page
        
        This method clicks the "Transfer Funds" link to go to the transfer page.
        """
        # Log that we're navigating to transfer funds page
        logger.info("Navigating to transfer funds page")
        # Click the Transfer Funds link
        self.click(self.TRANSFER_FUNDS_LINK)
    
    @allure.step("Verify transfer funds page title")
    # Records "Verify transfer funds page title" in Allure report
    def verify_page_title(self, expected="Transfer Funds"):
        """
        Verify transfer funds page title
        
        This method checks that the page title matches what we expect.
        This confirms we're on the correct page.
        
        Args:
            expected: The title text we expect to see (default: "Transfer Funds")
        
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
    
    @allure.step("Verify transfer button is displayed")
    # Records "Verify transfer button is displayed" in Allure report
    def verify_transfer_button_displayed(self):
        """
        Verify transfer button is visible
        
        This method checks that the Transfer button is visible on the page.
        This confirms the form is loaded and ready to use.
        
        Returns:
            True if button is displayed
        
        Raises:
            AssertionError: If button is not displayed
        """
        # Check if Transfer button is displayed
        is_displayed = self.is_displayed(self.TRANSFER_BUTTON)
        # If not displayed, raise an error
        assert is_displayed, "Transfer button is not displayed"
        # Log that button is displayed
        logger.info("Transfer button is displayed")
        # Return True to indicate success
        return True
    
    @allure.step("Transfer amount: {amount}")
    # Records "Transfer amount: [amount]" in Allure report
    def transfer_funds(self, amount, from_account_idx=0, to_account_idx=1):
        """
        Transfer funds between accounts
        
        This method performs the complete fund transfer process:
        1. Waits for form to be ready
        2. Formats and enters the transfer amount (with retry logic)
        3. Selects source account (with retries)
        4. Selects destination account
        5. Submits the transfer
        
        This method has robust error handling and retry logic because amount input
        can be tricky on some websites.
        
        Args:
            amount: Amount to transfer (can be number or string like "100" or "100.50")
            from_account_idx: Index of source account in dropdown (0 = first account)
            to_account_idx: Index of destination account in dropdown (1 = second account)
        """
        # Log how much we're transferring
        logger.info(f"Transferring amount: {amount}")
        
        # STEP 1: Wait for form elements to be ready
        # Wait for amount input field to be visible
        self.wait_for_visibility(self.AMOUNT_INPUT)
        # Wait for from account dropdown to be visible
        self.wait_for_visibility(self.FROM_ACCOUNT_DROPDOWN)
        # Wait for to account dropdown to be visible
        self.wait_for_visibility(self.TO_ACCOUNT_DROPDOWN)
        
        # STEP 2: Format the amount
        # Enter amount first. Accept numeric input (int/float or numeric string).
        # Store formatted amount (with $ and two decimals) for later verification.
        try:
            # Try to convert amount to float (decimal number)
            amt_val = float(amount)
        except Exception:
            # If conversion fails (maybe amount has $ or commas), clean it first
            # This removes all characters except digits and decimal point
            cleaned = ''.join(ch for ch in str(amount) if (ch.isdigit() or ch == '.'))
            # Now convert the cleaned string to float
            amt_val = float(cleaned)
        # Format amount as currency: $XX.XX (e.g., "$100.00")
        formatted_amount = f"${amt_val:.2f}"
        # Store formatted amount for later verification (we'll check it matches in success message)
        # keep for verification
        self._last_transfer_amount = formatted_amount

        # STEP 3: Debug - inspect the amount input before trying to set value
        # This helps troubleshoot if amount input fails
        try:
            # Find the amount input element
            amount_elem = self.find_element(self.AMOUNT_INPUT)
            # Try to check if element is displayed
            try:
                displayed = amount_elem.is_displayed()
            except Exception:
                displayed = 'unknown'
            # Try to check if element is enabled
            try:
                enabled = amount_elem.is_enabled()
            except Exception:
                enabled = 'unknown'
            # Get various attributes of the element (helps debug)
            attrs = {}
            # Loop through common attributes to check
            for a in ('readonly', 'class', 'type', 'style', 'value', 'placeholder'):
                try:
                    # Try to get the attribute value
                    attrs[a] = amount_elem.get_attribute(a)
                except Exception:
                    # If getting attribute fails, set to None
                    attrs[a] = None

            # Get the full HTML of the element (outerHTML) via JavaScript
            # outerHTML via JS for full context
            try:
                # Execute JavaScript to get the full HTML code of the element
                outer = self.driver.execute_script('return arguments[0].outerHTML;', amount_elem)
            except Exception:
                outer = None

            # Log all the debug information
            logger.info(f"Amount input debug - displayed={displayed}, enabled={enabled}, attrs={attrs}")
            # If we got the HTML, log it at debug level (very detailed)
            if outer:
                logger.debug(f"Amount input outerHTML: {outer}")
        except Exception as e:
            # If debug inspection fails, log a warning but continue
            logger.warning(f"Could not locate amount input for debug: {e}")

        # STEP 4: Try to set the amount with explicit focus, click and slow typing
        try:
            # Find and ensure the amount field is ready
            amount_field = self.wait_for_visibility(self.AMOUNT_INPUT)
            
            # Try multiple ways to focus the field (make it active/selected)
            try:
                # Click the field first
                amount_field.click()
                # Use JavaScript to focus the field
                self.driver.execute_script("arguments[0].focus();", amount_field)
                # Small wait after focus to let page process
                self.driver.implicitly_wait(1)  # Small wait after focus
            except Exception as focus_e:
                # If focusing fails, log warning but continue
                logger.warning(f"Focus attempt failed: {focus_e}")
            
            # Enter the amount using slow typing (types one character at a time)
            # slow_typing=True helps with some websites that validate as you type
            self.enter_text(self.AMOUNT_INPUT, str(amt_val), slow_typing=True)
            logger.info("Amount set by normal entry with slow typing")
        except Exception as e:
            # If normal entry fails, try JavaScript fallback
            logger.warning(f"Normal entry failed for amount: {e}. Attempting JS fallback and capturing debug artifacts.")
            # capture screenshot and page source for debugging
            try:
                # Import datetime to create timestamp for screenshot name
                from datetime import datetime
                # Create timestamp string (e.g., "20231208_143022")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                # Create screenshot name with timestamp
                screenshot_name = f"amount_input_failure_{timestamp}"
                try:
                    # Try to take screenshot using our method
                    self.take_screenshot(screenshot_name)
                except Exception:
                    # fallback: direct save if our method fails
                    try:
                        # Make sure screenshots directory exists
                        Config.ensure_directories()
                        # Create full path for screenshot
                        ss_path = Config.SCREENSHOTS_DIR / f"{screenshot_name}.png"
                        # Save screenshot directly
                        self.driver.save_screenshot(str(ss_path))
                    except Exception:
                        pass

                # save page source (HTML of the page) for debugging
                try:
                    # Make sure reports directory exists
                    Config.ensure_directories()
                    # Create full path for page source file
                    ps_path = Config.REPORTS_DIR / f"{screenshot_name}.html"
                    # Open file in write mode and save the page HTML
                    with open(ps_path, 'w', encoding='utf-8') as f:
                        f.write(self.driver.page_source)
                except Exception:
                    pass
            except Exception:
                pass

            # JS fallback - use JavaScript to set the value directly
            try:
                # Get the ID of the amount input field (second part of locator tuple)
                field_id = self.AMOUNT_INPUT[1]
                # JavaScript code that:
                # 1. Finds the element by ID
                # 2. Sets its value
                # 3. Triggers 'input' and 'change' events (so website knows value changed)
                js = (
                    "var el = document.getElementById(arguments[0]);"
                    "if(el){ el.value = arguments[1]; el.dispatchEvent(new Event('input')); el.dispatchEvent(new Event('change')); }"
                )
                # Execute the JavaScript code
                self.driver.execute_script(js, field_id, str(amt_val))
                logger.info(f"Set amount via JS fallback: {amt_val}")
            except Exception as js_e:
                # If JavaScript also fails, log error and raise exception
                logger.error(f"Failed to set amount via JS: {js_e}")
                raise
        
        # STEP 5: Wait for any dynamic updates after amount entry and ensure form is ready
        # Some websites update the page after amount is entered
        self.driver.implicitly_wait(2)
        
        # STEP 6: Select source account with proper waits and retries
        # Import Select class - Selenium's helper for dropdown menus
        from selenium.webdriver.support.ui import Select
        # Set maximum number of retry attempts
        max_retries = 3
        # Variable to store the last error (in case all retries fail)
        last_error = None
        
        # Loop up to 3 times to select the source account
        for attempt in range(max_retries):
            try:
                # Wait for dropdown to be both present and interactive (clickable)
                from_elem = self.wait_for_clickable(self.FROM_ACCOUNT_DROPDOWN, timeout=10)
                # Scroll dropdown into view (makes sure it's visible)
                self.driver.execute_script("arguments[0].scrollIntoView(true);", from_elem)
                # Wait 1 second after scrolling
                self.driver.implicitly_wait(1)
                
                # Create Select object from the dropdown element
                from_dropdown = Select(from_elem)
                # Select the account at the specified index (0 = first account)
                from_dropdown.select_by_index(from_account_idx)
                # Log success
                logger.info(f"Successfully selected from account at index {from_account_idx}")
                # Break out of retry loop if successful
                break
            except Exception as e:
                # If selection fails, save the error
                last_error = e
                # Log warning about the failed attempt
                logger.warning(f"Attempt {attempt + 1} failed to select from account: {e}")
                # If this isn't the last attempt, wait before retrying
                if attempt < max_retries - 1:
                    self.driver.implicitly_wait(2)
                else:
                    # If this was the last attempt, raise an error
                    raise Exception(f"Failed to select from account after {max_retries} attempts: {last_error}")
        
        # STEP 7: Small wait between selections to avoid any race conditions
        # Race condition = when two things happen at the same time and cause problems
        self.driver.implicitly_wait(1)
        
        # STEP 8: Select destination account
        # Wait for destination dropdown to be clickable
        to_dropdown = Select(self.wait_for_clickable(self.TO_ACCOUNT_DROPDOWN))
        # Select the account at the specified index (1 = second account)
        to_dropdown.select_by_index(to_account_idx)
        
        # STEP 9: Submit transfer
        # Wait for Transfer button to be clickable, then click it
        self.wait_for_clickable(self.TRANSFER_BUTTON).click()
        # Log that transfer was submitted
        logger.info("Transfer submitted")
    
    @allure.step("Verify transfer success")
    # Records "Verify transfer success" in Allure report
    def verify_transfer_success(self):
        """
        Verify transfer completed successfully
        
        This method checks that:
        1. Success message container is visible
        2. Success message contains "Transfer Complete"
        3. Transfer amount matches what we sent
        4. Account IDs are present and valid
        
        Returns:
            True if transfer was successful
        
        Raises:
            AssertionError: If any verification fails
        """
        # STEP 1: Verify the success container exists and is visible
        # Wait for the showResult container (div that contains success message)
        result_div = self.wait_for_visibility((By.CSS_SELECTOR, "div#showResult"))

        # STEP 2: Check that container is actually visible (not hidden)
        # style should be empty (visible) - if style has "display:none", element is hidden
        style_attr = result_div.get_attribute('style') or ''
        # Assert that style is empty (means element is visible)
        assert style_attr.strip() == '', f"Expected result container to be visible with empty style, got: '{style_attr}'"

        # STEP 3: Check success message text
        # h1.title should contain Transfer Complete
        success_msg = self.get_text(self.SUCCESS_MESSAGE)
        # Assert that "Transfer Complete" is in the message
        assert "Transfer Complete" in success_msg, f"Transfer failed. Message: {success_msg}"

        # STEP 4: Verify amount and account ids populated as expected
        # Find elements that show the transfer details
        amount_span = self.find_element((By.ID, 'amountResult'))
        from_span = self.find_element((By.ID, 'fromAccountIdResult'))
        to_span = self.find_element((By.ID, 'toAccountIdResult'))

        # Get the amount text and remove extra spaces
        amount_text = amount_span.text.strip()
        # Log what amount was found
        logger.info(f"Amount in result: {amount_text}")

        # STEP 5: Verify amount matches what we sent
        # If we recorded the last transfer amount, compare; otherwise ensure a dollar value is present
        if hasattr(self, '_last_transfer_amount'):
            # Check that amount matches what we sent (should be formatted like "$100.00")
            assert amount_text == self._last_transfer_amount, f"Amount mismatch: expected {self._last_transfer_amount} but found {amount_text}"
        else:
            # If we didn't record the amount, just check it starts with $ (is a dollar amount)
            assert amount_text.startswith('$'), f"Expected dollar amount in result but found '{amount_text}'"

        # STEP 6: Basic checks for account ids
        # Get account IDs and remove extra spaces
        from_id = from_span.text.strip()
        to_id = to_span.text.strip()
        # Check that both IDs are numbers (digits only)
        # isdigit() returns True if string contains only digits
        assert from_id.isdigit() and to_id.isdigit(), f"Account ids missing or invalid: from={from_id}, to={to_id}"

        # Log successful transfer with all details
        logger.info(f"Transfer successful: amount={amount_text}, from={from_id}, to={to_id}")
        # Return True to indicate success
        return True
