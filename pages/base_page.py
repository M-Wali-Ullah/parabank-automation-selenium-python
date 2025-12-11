"""
Base Page class with common methods for all page objects

This file implements the BASE CLASS for Page Object Model (POM) pattern.
In POM, each web page is represented as a Python class.
All page classes inherit from BasePage to get common functionality.
This reduces code duplication and makes maintenance easier.
"""
# Import WebDriverWait - waits for elements to appear on page
from selenium.webdriver.support.ui import WebDriverWait
# Import expected_conditions - provides conditions to wait for (like element visible, clickable)
from selenium.webdriver.support import expected_conditions as EC
# Import exception classes - these are errors that can occur during automation
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementNotInteractableException
# Import By - used to locate elements on page (by ID, name, CSS selector, etc.)
from selenium.webdriver.common.by import By
# Import Config - contains all project settings (URLs, timeouts, etc.)
from config.config import Config
# Import get_logger - function to create logger for recording test steps
from utils.logger import get_logger
# Import allure - library for creating beautiful test reports
import allure

# Create a logger for this file - logs will show messages from base_page.py
logger = get_logger(__name__)


class BasePage:
    """
    Base page class with common methods
    
    This is the PARENT CLASS that all page objects inherit from.
    It contains methods that are used on every page (click, enter text, find elements, etc.)
    Instead of writing these methods in every page class, we write them once here.
    """
    
    def __init__(self, driver):
        """
        Constructor method - runs automatically when you create a BasePage object
        
        Args:
            driver: The Selenium WebDriver object that controls the browser
        """
        # Store the driver in this object so all methods can use it
        self.driver = driver
        # Create a WebDriverWait object - this will wait up to EXPLICIT_WAIT seconds for elements
        # EXPLICIT_WAIT is defined in Config (usually 10 seconds)
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)
    
    @allure.step("Navigate to URL: {url}")
    # @allure.step is a DECORATOR - it tells Allure reporting to record this step
    # When this method runs, Allure will show "Navigate to URL: [url]" in the test report
    def navigate_to(self, url):
        """
        Navigate to specified URL
        
        This method opens a web page in the browser.
        Args:
            url: The web address to navigate to (e.g., "https://example.com")
        """
        # Log the action - this message will appear in the log file
        logger.info(f"Navigating to: {url}")
        # Use Selenium driver to open the URL in the browser
        self.driver.get(url)
    
    @allure.step("Find element: {locator}")
    # This decorator records "Find element: [locator]" in Allure report
    def find_element(self, locator, timeout=None):
        """
        Find element with explicit wait
        
        This method finds a single element on the page and waits for it to appear.
        A locator is like an address that tells Selenium where to find the element.
        Example locator: (By.ID, "username") means "find element with id='username'"
        
        Args:
            locator: Tuple like (By.ID, "element_id") or (By.NAME, "element_name")
            timeout: How long to wait (in seconds). If None, uses default from Config.
        
        Returns:
            The found element (a WebElement object)
        
        Raises:
            TimeoutException: If element is not found within the timeout period
        """
        try:
            # If timeout is provided, use it; otherwise use the default from Config
            wait_time = timeout or Config.EXPLICIT_WAIT
            # Create a WebDriverWait object with the specified wait time
            wait = WebDriverWait(self.driver, wait_time)
            # Wait until the element is present (exists in HTML) on the page
            # EC.presence_of_element_located means "wait until element exists"
            element = wait.until(EC.presence_of_element_located(locator))
            # Log that we found the element (debug level = detailed info)
            logger.debug(f"Element found: {locator}")
            # Return the element so the caller can use it
            return element
        except TimeoutException:
            # If element is not found within timeout, log an error
            logger.error(f"Element not found: {locator}")
            # Re-raise the exception so the test knows something went wrong
            raise
    
    @allure.step("Find elements: {locator}")
    # Records "Find elements: [locator]" in Allure report
    def find_elements(self, locator):
        """
        Find multiple elements
        
        This method finds ALL elements that match the locator (not just the first one).
        For example, if you search for all buttons, it returns a list of all buttons.
        
        Args:
            locator: Tuple like (By.CSS_SELECTOR, "button") to find all buttons
        
        Returns:
            List of WebElement objects (can be empty if none found)
        """
        # *locator "unpacks" the tuple - if locator is (By.ID, "name"), it becomes By.ID, "name"
        # find_elements returns a list of all matching elements
        return self.driver.find_elements(*locator)
    
    @allure.step("Click element: {locator}")
    # Records "Click element: [locator]" in Allure report
    def click(self, locator):
        """
        Click on element
        
        This method clicks on a web element (like a button or link).
        It waits for the element to be clickable before clicking.
        
        Args:
            locator: Tuple that identifies the element to click
        """
        # Wait until element is clickable (visible AND enabled)
        # element_to_be_clickable means element must be visible and not disabled
        element = self.wait.until(EC.element_to_be_clickable(locator))
        # Perform the click action
        element.click()
        # Log that we clicked the element
        logger.info(f"Clicked element: {locator}")
    
    @allure.step("Enter text: '{text}' into {locator}")
    # Records "Enter text: '[text]' into [locator]" in Allure report
    def enter_text(self, locator, text, slow_typing=False):
        """
        Enter text into input field with optional slow typing
        
        This method types text into an input field (like username or password fields).
        It has retry logic and multiple fallback strategies to handle tricky web pages.
        
        Args:
            locator: Tuple that identifies the input field
            text: The text to type into the field
            slow_typing: If True, types one character at a time with delays (useful for some websites)
        """
        # Import time module - used to add delays (pauses) in the code
        import time
        
        # Wait 1 second before starting - gives page time to load
        time.sleep(1)
        
        # Try to get the element - we'll try multiple times if it fails
        element = None
        # Loop up to 3 times - if first attempt fails, try again
        for attempt in range(3):  # Try up to 3 times
            try:
                # Scroll element into view first - some elements are off-screen
                try:
                    # Find the element first
                    temp_element = self.find_element(locator)
                    # Use JavaScript to scroll the element into view
                    # arguments[0] is the element we pass to JavaScript
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", temp_element)
                    # Wait 0.5 seconds for scroll animation to complete
                    time.sleep(0.5)  # Wait for scroll
                except Exception as scroll_e:
                    # If scrolling fails, log a warning but continue
                    logger.warning(f"Scroll into view failed: {scroll_e}")
                
                # Wait for element to be clickable (visible and enabled)
                element = self.wait_for_clickable(locator)
                # Try to focus the element - this makes it active/selected
                try:
                    # Use JavaScript to focus the element (like clicking on it)
                    self.driver.execute_script("arguments[0].focus();", element)
                    # Wait 0.5 seconds after focusing
                    time.sleep(0.5)
                except Exception as focus_e:
                    # If focusing fails, log warning but continue
                    logger.warning(f"Focus attempt failed: {focus_e}")
                # If we got here, element is ready - break out of the retry loop
                break
            except Exception as e:
                # If this is the last attempt (attempt 2, since we start at 0)
                if attempt == 2:  # Last attempt
                    # Final fallback - just find the element if it's visible (don't require clickable)
                    element = self.wait_for_visibility(locator)
                    logger.warning(f"Fallback to visible element after clickable attempts failed")
                else:
                    # Not the last attempt - log warning and wait before retrying
                    logger.warning(f"Attempt {attempt + 1} to get clickable element failed: {e}")
                    time.sleep(1)
        
        # If we still don't have an element after all attempts, raise an error
        if not element:
            raise Exception(f"Could not interact with element: {locator}")
            
        # Try to clear any existing text in the field
        try:
            # Use Selenium's clear() method to remove existing text
            element.clear()
            # Wait 0.5 seconds after clearing
            time.sleep(0.5)  # Wait after clearing
        except ElementNotInteractableException:
            # If Selenium can't clear it (element might be read-only or special), use JavaScript
            # element can't be cleared via Selenium; fallback to JS clear
            try:
                # Use JavaScript to clear the field:
                # - Set value to empty string
                # - Dispatch 'input' event so website knows value changed
                self.driver.execute_script("arguments[0].value = ''; arguments[0].dispatchEvent(new Event('input'));", element)
                logger.warning(f"Used JS fallback to clear text for {locator}")
                # Wait 0.5 seconds after JavaScript clear
                time.sleep(0.5)  # Wait after JS clear
            except Exception as js_e:
                # If JavaScript clear also fails, log error and stop
                logger.error(f"Failed to clear via JS for {locator}: {js_e}")
                raise

        # Now type the text into the field
        try:
            # Check if slow_typing is enabled
            if slow_typing:
                # Slow typing types one character at a time - useful for some websites
                # Try a more robust JS approach first for numeric inputs
                try:
                    # Focus the element using JavaScript
                    self.driver.execute_script("arguments[0].focus();", element)
                    time.sleep(0.5)
                    
                    # Clear using JavaScript (more reliable for some fields)
                    # We set value to empty, then trigger 'input' and 'change' events
                    self.driver.execute_script(
                        "arguments[0].value = ''; " +
                        "arguments[0].dispatchEvent(new Event('input')); " +
                        "arguments[0].dispatchEvent(new Event('change'));",
                        element
                    )
                    time.sleep(0.5)
                    
                    # Type each character one by one with delays
                    current_text = ""
                    # Loop through each character in the text
                    for char in text:
                        # Add this character to the text we've typed so far
                        current_text += char
                        # Use JavaScript to set the value and trigger events
                        # This makes the website think a real user is typing
                        self.driver.execute_script(
                            "arguments[0].value = arguments[1];" +
                            "arguments[0].dispatchEvent(new Event('input'));" +
                            "arguments[0].dispatchEvent(new Event('change'));",
                            element, current_text
                        )
                        # Wait 0.2 seconds (200 milliseconds) between each character
                        time.sleep(0.2)  # 200ms delay between characters
                        
                    # After typing all characters, trigger final events
                    # 'change' event = field value changed
                    # 'blur' event = field lost focus (user clicked away)
                    self.driver.execute_script(
                        "arguments[0].dispatchEvent(new Event('change')); " +
                        "arguments[0].blur();",
                        element
                    )
                    logger.info(f"Set text via enhanced JS approach: {text}")
                    
                except Exception as js_e:
                    # If JavaScript approach fails, try normal Selenium typing
                    logger.warning(f"Enhanced JS input failed: {js_e}, trying normal typing")
                    # Fall back to normal character-by-character typing
                    element.clear()
                    time.sleep(0.5)
                    # Type each character one at a time with Selenium
                    for char in text:
                        element.send_keys(char)
                        time.sleep(0.2)  # 200ms delay
            else:
                # Normal typing - type all text at once (faster)
                element.send_keys(text)
                
        except ElementNotInteractableException as e:
            # If element can't be typed into, log error and stop
            logger.error(f"Element not interactable: {e}")
            raise
                
        # Wait 1 second after entering text - gives page time to process
        time.sleep(1)
        # Log that we successfully entered text
        logger.info(f"Entered text into {locator}")
    
    @allure.step("Get text from element: {locator}")
    # Records "Get text from element: [locator]" in Allure report
    def get_text(self, locator):
        """
        Get text from element
        
        This method reads the visible text from a web element.
        For example, if a button says "Submit", this returns "Submit".
        
        Args:
            locator: Tuple that identifies the element
        
        Returns:
            String containing the text displayed in the element
        """
        # Find the element first
        element = self.find_element(locator)
        # Get the text property of the element (the visible text)
        text = element.text
        # Log what text we found (debug level = detailed info)
        logger.debug(f"Got text from {locator}: {text}")
        # Return the text
        return text
    
    @allure.step("Get attribute '{attribute}' from element: {locator}")
    # Records "Get attribute '[attribute]' from element: [locator]" in Allure report
    def get_attribute(self, locator, attribute):
        """
        Get attribute value from element
        
        HTML elements have attributes like id, class, href, value, etc.
        This method gets the value of a specific attribute.
        Example: get_attribute(button_locator, "id") returns the button's id.
        
        Args:
            locator: Tuple that identifies the element
            attribute: Name of the attribute to get (e.g., "id", "class", "href")
        
        Returns:
            String value of the attribute, or None if attribute doesn't exist
        """
        # Find the element
        element = self.find_element(locator)
        # Get the attribute value
        return element.get_attribute(attribute)
    
    @allure.step("Check if element is displayed: {locator}")
    # Records "Check if element is displayed: [locator]" in Allure report
    def is_displayed(self, locator, timeout=5):
        """
        Check if element is displayed
        
        This method checks if an element is visible on the page.
        Returns True if visible, False if not found or not visible.
        
        Args:
            locator: Tuple that identifies the element
            timeout: How long to wait (default 5 seconds)
        
        Returns:
            True if element is visible, False otherwise
        """
        try:
            # Create a wait object with the specified timeout
            wait = WebDriverWait(self.driver, timeout)
            # Wait until element is visible
            element = wait.until(EC.visibility_of_element_located(locator))
            # Check if element is displayed (double-check)
            return element.is_displayed()
        except (TimeoutException, NoSuchElementException):
            # If element not found or timeout, return False (not an error)
            return False
    
    @allure.step("Check if element is enabled: {locator}")
    # Records "Check if element is enabled: [locator]" in Allure report
    def is_enabled(self, locator):
        """
        Check if element is enabled
        
        This checks if an element is enabled (can be clicked/used).
        Disabled elements exist but can't be interacted with.
        
        Args:
            locator: Tuple that identifies the element
        
        Returns:
            True if enabled, False if disabled
        """
        # Find the element
        element = self.find_element(locator)
        # Check if it's enabled
        return element.is_enabled()
    
    @allure.step("Wait for element to be visible: {locator}")
    # Records "Wait for element to be visible: [locator]" in Allure report
    def wait_for_visibility(self, locator, timeout=None):
        """
        Wait for element to be visible
        
        This method waits until an element becomes visible on the page.
        Useful when elements appear after page loads or animations.
        
        Args:
            locator: Tuple that identifies the element
            timeout: How long to wait (uses Config default if None)
        
        Returns:
            The visible WebElement object
        """
        # Use provided timeout or default from Config
        wait_time = timeout or Config.EXPLICIT_WAIT
        # Create wait object
        wait = WebDriverWait(self.driver, wait_time)
        # Wait until element is visible
        return wait.until(EC.visibility_of_element_located(locator))
    
    @allure.step("Wait for element to be clickable: {locator}")
    # Records "Wait for element to be clickable: [locator]" in Allure report
    def wait_for_clickable(self, locator, timeout=None):
        """
        Wait for element to be clickable
        
        This method waits until an element is both visible AND clickable.
        An element is clickable when it's visible and not disabled.
        
        Args:
            locator: Tuple that identifies the element
            timeout: How long to wait (uses Config default if None)
        
        Returns:
            The clickable WebElement object
        """
        # Use provided timeout or default from Config
        wait_time = timeout or Config.EXPLICIT_WAIT
        # Create wait object
        wait = WebDriverWait(self.driver, wait_time)
        # Wait until element is clickable
        return wait.until(EC.element_to_be_clickable(locator))
    
    @allure.step("Get page title")
    # Records "Get page title" in Allure report
    def get_page_title(self):
        """
        Get current page title
        
        This gets the title of the current web page (shown in browser tab).
        
        Returns:
            String containing the page title
        """
        # Get the page title from the browser
        title = self.driver.title
        # Log the title
        logger.info(f"Page title: {title}")
        # Return the title
        return title
    
    @allure.step("Get current URL")
    # Records "Get current URL" in Allure report
    def get_current_url(self):
        """
        Get current URL
        
        This gets the web address (URL) of the current page.
        
        Returns:
            String containing the current URL
        """
        # Get the current URL from the browser
        url = self.driver.current_url
        # Log the URL
        logger.info(f"Current URL: {url}")
        # Return the URL
        return url
    
    @allure.step("Select dropdown by visible text: '{text}'")
    # Records "Select dropdown by visible text: '[text]'" in Allure report
    def select_dropdown_by_text(self, locator, text):
        """
        Select dropdown option by visible text
        
        This method selects an option from a dropdown menu by matching the visible text.
        Example: If dropdown has "Option 1", "Option 2", you can select "Option 1".
        
        Args:
            locator: Tuple that identifies the dropdown element
            text: The visible text of the option to select
        """
        # Import Select class - Selenium's helper for dropdown menus
        from selenium.webdriver.support.ui import Select
        # Find the dropdown element
        element = self.find_element(locator)
        # Create a Select object from the element
        select = Select(element)
        # Select the option that matches the text
        select.select_by_visible_text(text)
        # Log what we selected
        logger.info(f"Selected '{text}' from dropdown")
    
    @allure.step("Take screenshot: {name}")
    # Records "Take screenshot: [name]" in Allure report
    def take_screenshot(self, name):
        """
        Take screenshot and attach to Allure report
        
        This method takes a picture of the current browser window.
        Screenshots are saved to disk and attached to test reports.
        Very useful for debugging when tests fail.
        
        Args:
            name: Name for the screenshot file (without .png extension)
        """
        # Make sure the screenshots directory exists
        Config.ensure_directories()
        # Create the full path for the screenshot file
        # Path / f"{name}.png" combines directory path with filename
        screenshot_path = Config.SCREENSHOTS_DIR / f"{name}.png"
        # Save screenshot to file
        self.driver.save_screenshot(str(screenshot_path))
        # Also attach screenshot to Allure report (for beautiful HTML reports)
        allure.attach(
            # Get screenshot as PNG image data
            self.driver.get_screenshot_as_png(),
            # Name shown in Allure report
            name=name,
            # Tell Allure this is a PNG image
            attachment_type=allure.attachment_type.PNG
        )
        # Log that screenshot was saved
        logger.info(f"Screenshot saved: {name}")