"""
WebDriver Factory for browser initialization

This file creates and configures WebDriver instances (browsers) for test automation.
A "factory" is a design pattern that creates objects - in this case, it creates browsers.

WebDriver is the Selenium component that controls the browser.
This file supports Chrome, Firefox, and Edge browsers.
"""
# Import os - used to check if files exist
import os
# Import sys - used to get system information (for error messages)
import sys
# Import webdriver - Selenium's main module for controlling browsers
from selenium import webdriver
# Import FirefoxService - used to configure Firefox driver
from selenium.webdriver.firefox.service import Service as FirefoxService
# Import EdgeService - used to configure Edge driver
from selenium.webdriver.edge.service import Service as EdgeService
# Import GeckoDriverManager - automatically downloads Firefox driver if needed
from webdriver_manager.firefox import GeckoDriverManager
# Import EdgeChromiumDriverManager - automatically downloads Edge driver if needed
from webdriver_manager.microsoft import EdgeChromiumDriverManager
# Import Config - to get browser settings
from config.config import Config


class DriverFactory:
    """
    Factory class for creating WebDriver instances
    
    This class has methods to create and configure different browsers.
    It uses @staticmethod which means you can call methods without creating an object.
    Example: DriverFactory.get_driver() (not DriverFactory().get_driver())
    """
    
    @staticmethod
    # @staticmethod means this method belongs to the class, not an instance
    def get_driver(browser=None):
        """
        Get WebDriver instance based on browser type
        
        This is the main method - call this to get a browser ready for testing.
        It figures out which browser to use and creates it.
        
        Args:
            browser (str): Browser name (chrome, firefox, edge)
                          If None, uses the default from Config.BROWSER
        
        Returns:
            WebDriver: Configured WebDriver instance (ready to use)
        
        Raises:
            ValueError: If browser type is not supported
        """
        # If browser not specified, use default from Config
        browser = browser or Config.BROWSER
        # Convert to lowercase (so "Chrome" becomes "chrome")
        browser = browser.lower()
        
        # Check which browser was requested and create it
        if browser == "chrome":
            # Create Chrome browser
            return DriverFactory._get_chrome_driver()
        elif browser == "firefox":
            # Create Firefox browser
            return DriverFactory._get_firefox_driver()
        elif browser == "edge":
            # Create Edge browser
            return DriverFactory._get_edge_driver()
        else:
            # Browser not supported, raise an error
            raise ValueError(f"Unsupported browser: {browser}")
    
    @staticmethod
    # _get_chrome_driver starts with underscore = "private" method (internal use only)
    def _get_chrome_driver():
        """
        Configure and return Chrome WebDriver
        
        This method creates a Chrome browser with specific settings.
        Chrome is the default browser for this project.
        
        Returns:
            WebDriver: Configured Chrome WebDriver instance
        
        Raises:
            Exception: If Chrome driver cannot be initialized
        """
        # Create ChromeOptions object - this holds all Chrome settings
        options = webdriver.ChromeOptions()
        
        # Check if headless mode is enabled
        if Config.HEADLESS:
            # Headless = run browser without showing window (faster, but can't see it)
            # "--headless=new" = use the new headless mode (better than old one)
            options.add_argument("--headless=new")
        
        # Add browser arguments (settings)
        # --start-maximized = open browser in full screen
        options.add_argument("--start-maximized")
        # --disable-notifications = don't show browser notifications
        options.add_argument("--disable-notifications")
        # --disable-popup-blocking = allow popups (some websites need this)
        options.add_argument("--disable-popup-blocking")
        # --disable-blink-features=AutomationControlled = hide that we're automating
        # Some websites block automation, this helps avoid detection
        options.add_argument("--disable-blink-features=AutomationControlled")
        # excludeSwitches = remove certain Chrome features
        # "enable-logging" = don't show Chrome's internal logs (reduces noise)
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        
        try:
            # Create and return the driver instance
            # webdriver.Chrome(options=options) creates Chrome browser with our settings
            driver = webdriver.Chrome(options=options)
            
            # Apply common settings (timeouts, etc.)
            DriverFactory._configure_driver(driver)
            # Return the configured driver
            return driver
            
        except Exception as e:
            # If something goes wrong, print helpful error message
            print(f"✗ Error initializing Chrome driver: {str(e)}")
            # Print system information to help debug
            print(f"✗ Additional info: Python: {sys.version}, OS: {os.name}, Platform: {sys.platform}")
            # Re-raise the exception so caller knows it failed
            raise
    
    @staticmethod
    def _get_firefox_driver():
        """
        Configure and return Firefox WebDriver
        
        This method creates a Firefox browser with specific settings.
        Firefox requires GeckoDriver (similar to ChromeDriver for Chrome).
        
        Returns:
            WebDriver: Configured Firefox WebDriver instance
        
        Raises:
            Exception: If Firefox driver cannot be initialized
        """
        # Create FirefoxOptions object - this holds all Firefox settings
        options = webdriver.FirefoxOptions()
        
        # Check if headless mode is enabled
        if Config.HEADLESS:
            # Headless = run browser without showing window
            options.add_argument("--headless")
        
        try:
            # GeckoDriverManager automatically downloads GeckoDriver if needed
            # GeckoDriver is the program that controls Firefox (like ChromeDriver for Chrome)
            gecko_driver_path = GeckoDriverManager().install()
            
            # Verify that GeckoDriver file actually exists
            if not os.path.exists(gecko_driver_path):
                # If file doesn't exist, raise an error
                raise FileNotFoundError(f"GeckoDriver not found at: {gecko_driver_path}")
            
            # Print success message showing where GeckoDriver is located
            print(f"✓ Using GeckoDriver: {gecko_driver_path}")
            
            # Create FirefoxService - tells Selenium where to find GeckoDriver
            service = FirefoxService(gecko_driver_path)
            # Create Firefox browser with our service and options
            driver = webdriver.Firefox(service=service, options=options)
            # Maximize the browser window
            driver.maximize_window()
            
            # Apply common settings (timeouts, etc.)
            DriverFactory._configure_driver(driver)
            # Return the configured driver
            return driver
            
        except Exception as e:
            # If something goes wrong, print error message
            print(f"✗ Error initializing Firefox driver: {str(e)}")
            # Re-raise the exception
            raise
    
    @staticmethod
    def _get_edge_driver():
        """
        Configure and return Edge WebDriver
        
        This method creates a Microsoft Edge browser with specific settings.
        Edge requires EdgeDriver (similar to ChromeDriver).
        
        Returns:
            WebDriver: Configured Edge WebDriver instance
        
        Raises:
            Exception: If Edge driver cannot be initialized
        """
        # Create EdgeOptions object - this holds all Edge settings
        options = webdriver.EdgeOptions()
        
        # Check if headless mode is enabled
        if Config.HEADLESS:
            # Headless = run browser without showing window
            options.add_argument("--headless")
        
        # Add browser arguments
        # --start-maximized = open browser in full screen
        options.add_argument("--start-maximized")
        
        try:
            # Download EdgeDriver
            # EdgeChromiumDriverManager automatically downloads EdgeDriver if needed
            edge_driver_path = EdgeChromiumDriverManager().install()
            
            # Verify that EdgeDriver file actually exists
            if not os.path.exists(edge_driver_path):
                # If file doesn't exist, raise an error
                raise FileNotFoundError(f"EdgeDriver not found at: {edge_driver_path}")
            
            # Print success message showing where EdgeDriver is located
            print(f"✓ Using EdgeDriver: {edge_driver_path}")
            
            # Create EdgeService - tells Selenium where to find EdgeDriver
            service = EdgeService(edge_driver_path)
            # Create Edge browser with our service and options
            driver = webdriver.Edge(service=service, options=options)
            
            # Apply common settings (timeouts, etc.)
            DriverFactory._configure_driver(driver)
            # Return the configured driver
            return driver
            
        except Exception as e:
            # If something goes wrong, print error message
            print(f"✗ Error initializing Edge driver: {str(e)}")
            # Re-raise the exception
            raise
    
    @staticmethod
    def _configure_driver(driver):
        """
        Apply common configurations to WebDriver
        
        This method sets timeouts and other common settings for any browser.
        It's called after creating the browser to apply standard settings.
        
        Args:
            driver: The WebDriver instance to configure
        """
        # Set implicit wait - how long Selenium waits for elements (in seconds)
        # If element not found immediately, wait up to IMPLICIT_WAIT seconds
        driver.implicitly_wait(Config.IMPLICIT_WAIT)
        # Set page load timeout - how long to wait for page to load (in seconds)
        # If page takes longer than this, raise an error
        driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)
