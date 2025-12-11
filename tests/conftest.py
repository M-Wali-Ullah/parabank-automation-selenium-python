"""
Pytest configuration and fixtures

This file contains pytest FIXTURES - reusable setup code that runs before/after tests.
Fixtures are like "preparation functions" that get things ready for tests.

KEY CONCEPTS:
- Fixture = function that prepares something for a test (like opening a browser)
- @pytest.fixture = decorator that makes a function into a fixture
- scope = how long fixture lasts ("function" = each test, "session" = all tests)
- autouse = automatically run fixture (don't need to request it)
- yield = split fixture into setup (before) and teardown (after) code

When a test needs something (like a browser), it just asks for the fixture by name.
Pytest automatically runs the fixture and gives the test what it needs.
"""
# Import pytest - the testing framework
import pytest
# Import allure - library for beautiful test reports
import allure
# Import datetime - used to create timestamps
from datetime import datetime
# Import uuid - used to generate unique IDs
import uuid
# Import time - used for delays
import time
# Import Faker - library that generates fake data (names, addresses, etc.)
from faker import Faker
# Import WebDriverException - exception type for browser errors
from selenium.common.exceptions import WebDriverException

# Import Config - project settings
from config.config import Config
# Import DriverFactory - creates browsers
from utils.driver_factory import DriverFactory
# Import get_logger - creates logger
from utils.logger import get_logger
# Import LoginPage - page object for login
from pages.login_page import LoginPage
# Import RegisterPage - page object for registration
from pages.register_page import RegisterPage
# Import os - used to read environment variables
import os

# Create a logger for this file
logger = get_logger(__name__)
# Create a Faker instance - used to generate fake data
fake = Faker()


@pytest.fixture(scope="session", autouse=True)
# @pytest.fixture = makes this function a fixture
# scope="session" = run once for entire test session (all tests)
# autouse=True = automatically run this fixture (tests don't need to request it)
def setup_directories():
    """
    Ensure all necessary directories exist
    
    This fixture runs automatically at the start of all tests.
    It creates the folders we need (reports, screenshots, logs).
    Since it's session scope, it only runs once (not before each test).
    """
    # Create all necessary directories (reports, screenshots, logs)
    Config.ensure_directories()
    # Log that directories were initialized
    logger.info("Test directories initialized")


@pytest.fixture(scope="function")
# @pytest.fixture = makes this function a fixture
# scope="function" = create new driver for each test function
# request = pytest object that gives info about the test (like test name)
def driver(request):
    """
    Fixture to initialize and quit WebDriver
    
    This is the MOST IMPORTANT fixture - it creates the browser for each test.
    When a test needs a browser, it just adds "driver" as a parameter.
    Pytest automatically calls this fixture and gives the test the browser.
    
    Scope: function - creates new driver for each test
    This means each test gets a fresh browser (tests don't interfere with each other).
    
    Args:
        request: Pytest request object (contains test information)
    
    Yields:
        WebDriver: The browser instance (available to the test)
    
    The "yield" keyword splits this into two parts:
    - Before yield = setup (create browser) - runs before test
    - After yield = teardown (close browser) - runs after test
    """
    # Log which test is starting
    logger.info(f"Initializing WebDriver for test: {request.node.name}")
    
    # Initialize driver_instance to None (in case creation fails)
    driver_instance = None
    try:
        # Create a new browser using DriverFactory
        driver_instance = DriverFactory.get_driver()
        # Maximize the browser window (full screen)
        driver_instance.maximize_window()
        
        # YIELD = give the browser to the test
        # Code after yield runs AFTER the test finishes (cleanup)
        yield driver_instance
        
    except WebDriverException as e:
        # If browser creation fails, log error and raise exception
        logger.error(f"WebDriver error: {str(e)}")
        raise
    
    finally:
        # FINALLY block always runs, even if there's an error
        # This ensures browser is always closed, even if test crashes
        if driver_instance:
            # Log that we're closing the browser
            logger.info(f"Closing WebDriver for test: {request.node.name}")
            # Close the browser (quit() closes browser and ends WebDriver session)
            driver_instance.quit()


@pytest.fixture(scope="function")
# scope="function" = create new page object for each test
# driver = this fixture depends on the "driver" fixture (pytest automatically provides it)
def login_page(driver):
    """
    Fixture for LoginPage
    
    This fixture creates a LoginPage object and navigates to the login page.
    Tests can use this by adding "login_page" as a parameter.
    
    Args:
        driver: WebDriver instance (automatically provided by pytest from driver fixture)
    
    Returns:
        LoginPage: Page object ready to use (already navigated to login page)
    """
    # Create LoginPage object (pass the browser to it)
    page = LoginPage(driver)
    # Navigate to login page
    page.navigate_to_login()
    # Return the page object (test can use it)
    return page


@pytest.fixture(scope="function")
# scope="function" = create new page object for each test
# driver = depends on driver fixture
def register_page(driver):
    """
    Fixture for RegisterPage
    
    This fixture creates a RegisterPage object and navigates to the login page first.
    Tests can use this by adding "register_page" as a parameter.
    
    Args:
        driver: WebDriver instance (automatically provided by pytest)
    
    Returns:
        RegisterPage: Page object ready to use
    """
    # Create RegisterPage object
    page = RegisterPage(driver)
    # Navigate to login page first (registration link is on login page)
    page.navigate_to_login()
    # Return the page object
    return page


@pytest.fixture(scope="function")
# scope="function" = generate new data for each test
def generate_user_data():
    """
    Generate random user data for registration
    
    This fixture creates fake user data (name, address, etc.) for registration tests.
    Each test gets unique data, so tests don't conflict with each other.
    
    Returns:
        Dictionary containing user information (first_name, last_name, address, etc.)
    """
    # Create timestamp string (e.g., "20231208143022")
    # include milliseconds - [:-3] removes last 3 characters
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]  # include milliseconds
    # Generate unique ID (6 random hex characters)
    unique_suffix = uuid.uuid4().hex[:6]

    # Simpler unique username: timestamp + short uuid suffix
    # Combine "robo_" with unique suffix to create unique username
    username = f"robo_{unique_suffix}"

    # Create dictionary with fake user data
    user_data = {
        # Generate random first name (e.g., "John")
        'first_name': fake.first_name(),
        # Generate random last name (e.g., "Smith")
        'last_name': fake.last_name(),
        # Generate random street address
        'address': fake.street_address(),
        # Generate random city name
        'city': fake.city(),
        # Generate random US state abbreviation (e.g., "NY")
        'state': fake.state_abbr(),
        # Generate random zip code
        'zip_code': fake.zipcode(),
        # Generate random phone number in format ###-###-####
        'phone': fake.numerify(text='###-###-####'),
        # Generate random Social Security Number
        'ssn': fake.ssn(),
        # Use the unique username we created
        'username': username,
        # Use default password from Config
        'password': Config.DEFAULT_PASSWORD
    }
    
    # Log the generated username
    logger.info(f"Generated test user data: {user_data['username']}")
    # Return the user data dictionary
    return user_data


@pytest.fixture(scope="function")
def registered_user(driver, generate_user_data):
    """
    Fixture that registers a new user and returns credentials
    Use this when you need a fresh registered user for testing
    """
    register_page = RegisterPage(driver)
    login_page = LoginPage(driver)
    
    # Navigate and register with retry if username collision occurs
    attempts = 0
    success = False
    while attempts < Config.MAX_RETRY_ATTEMPTS and not success:
        attempts += 1
        logger.info(f"Registration attempt {attempts} for user: {generate_user_data['username']}")

        login_page.navigate_to_login()
        register_page.navigate_to_register()
        register_page.fill_registration_form(generate_user_data)
        register_page.submit_registration()

        # If username-specific error is present, regenerate username and retry
        try:
            if register_page.is_displayed(register_page.USERNAME_ERROR, timeout=2):
                logger.warning(f"Username collision detected for {generate_user_data['username']}. Retrying with a new username.")
                # regenerate a short unique suffix and update username (simpler)
                new_suffix = uuid.uuid4().hex[:6]
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]
                generate_user_data['username'] = f"testuser_{timestamp}_{new_suffix}"
                # small delay before retry
                time.sleep(1)
                continue
        except Exception:
            # If checking the username error raised, ignore and try to verify success below
            pass

        # Verify registration by message; if that fails, attempt to login as a fallback
        try:
            register_page.verify_registration_success(generate_user_data['username'])
            success = True
        except Exception:
            logger.warning(f"Registration success message not found for {generate_user_data['username']}, attempting login as fallback check")
            try:
                # try logging in to verify the account was created
                login_page.navigate_to_login()
                login_page.login(generate_user_data['username'], generate_user_data['password'])
                login_page.verify_login_success()
                logger.info(f"Verified registration by logging in as {generate_user_data['username']}")
                success = True
            except Exception:
                logger.warning(f"Fallback login verification failed for {generate_user_data['username']}")
                time.sleep(1)

    if not success:
        raise RuntimeError(f"Failed to register unique user after {Config.MAX_RETRY_ATTEMPTS} attempts")
    
    logger.info(f"Registered test user: {generate_user_data['username']}")
    
    return {
        'username': generate_user_data['username'],
        'password': generate_user_data['password'],
        'full_data': generate_user_data
    }


@pytest.fixture(scope="function")
def logged_in_user(driver, request):
    """
    Fixture that provides a logged-in user session.
    Priority:
    1. Use temp credentials if available
    2. If not found or login fails, register new user (auto-logs in)
    """
    login_page = LoginPage(driver)
    register_page = RegisterPage(driver)
    
    # Try to load existing credentials first
    saved_credentials = Config.load_temp_credentials()

    if saved_credentials:
        try:
            logger.info(f"Found saved credentials for user: {saved_credentials['username']}")
            login_page.navigate_to_login()
            login_page.login(saved_credentials['username'], saved_credentials['password'])
            if login_page.verify_login_success():
                logger.info("Successfully logged in with saved credentials")
                return saved_credentials
            logger.warning("Login with saved credentials failed")
        except Exception as e:
            logger.error(f"Error using saved credentials: {str(e)}")

    logger.info("No usable saved credentials found; attempting to create or wait for credentials")

    from utils.test_helper import register_and_login_user

    # Try to acquire lock to register a new user. If another worker is registering,
    # wait for the credentials file to appear instead.
    lock_acquired = Config.acquire_temp_creds_lock(timeout=30)
    try:
        if lock_acquired:
            # double-check in case a race caused creds to be created just before lock
            saved_credentials = Config.load_temp_credentials()
            if saved_credentials:
                try:
                    login_page.navigate_to_login()
                    login_page.login(saved_credentials['username'], saved_credentials['password'])
                    if login_page.verify_login_success():
                        logger.info("Successfully logged in with credentials created by another worker")
                        return saved_credentials
                except Exception:
                    pass

            # Register a new user and save credentials
            logger.info("Registering new user...")
            credentials = register_and_login_user(driver)
            return credentials
        else:
            # Could not acquire lock; wait for the credentials file to appear
            logger.info("Another worker may be creating credentials; waiting for file to appear")
            wait_deadline = time.time() + 30
            while time.time() < wait_deadline:
                saved_credentials = Config.load_temp_credentials()
                if saved_credentials:
                    try:
                        login_page.navigate_to_login()
                        login_page.login(saved_credentials['username'], saved_credentials['password'])
                        if login_page.verify_login_success():
                            logger.info("Successfully logged in with credentials created by another worker")
                            return saved_credentials
                    except Exception:
                        pass
                time.sleep(1)
            raise RuntimeError("Timed out waiting for temp credentials to be created by another worker")
    finally:
        if lock_acquired:
            Config.release_temp_creds_lock()


@pytest.fixture(scope="function")
# scope="function" = generate new data for each test
def bill_payment_data():
    """
    Generate bill payment test data
    
    This fixture creates fake data for bill payment tests.
    It generates payee information (who you're paying) and payment amount.
    
    Returns:
        Dictionary containing bill payment information
    """
    # Return dictionary with fake bill payment data
    return {
        # Generate random company name (who you're paying)
        'payee_name': fake.company(),
        # Generate random street address
        'address': fake.street_address(),
        # Generate random city
        'city': fake.city(),
        # Generate random state abbreviation
        'state': fake.state_abbr(),
        # Generate random zip code
        'zip_code': fake.zipcode(),
        # Generate random phone number
        'phone': fake.numerify(text='###-###-####'),
        # Generate random account number (6 digits)
        'account_number': fake.numerify(text='######'),
        # Generate random amount (3 digits, 1 decimal, e.g., "150.5")
        'amount': fake.numerify(text='###.#')
    }


# PYTEST HOOKS - Special functions that pytest calls automatically
# Pytest hooks let you run code at specific times (like when a test fails)

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
# @pytest.hookimpl = marks this as a pytest hook (special function)
# tryfirst=True = run this hook before others
# hookwrapper=True = wrap around the test execution (can see results)
def pytest_runtest_makereport(item, call):
    """
    Hook to capture test results and take screenshots on failure
    
    This is a PYTEST HOOK - pytest automatically calls this function.
    It runs after each test and can see if the test passed or failed.
    If test failed, it takes a screenshot automatically.
    
    Args:
        item: The test item (contains test information)
        call: Information about the test execution
    """
    # yield = let the test run, then get the result
    outcome = yield
    # Get the test report (contains pass/fail status)
    report = outcome.get_result()
    
    # Add test result to item for use in fixtures
    # This allows other fixtures to know if test passed/failed
    setattr(item, f"report_{report.when}", report)
    
    # Take screenshot on test failure
    # report.when == "call" = test execution phase (not setup/teardown)
    # report.failed = test failed
    if report.when == "call" and report.failed:
        # Get the driver (browser) from the test
        driver = item.funcargs.get('driver')
        # If driver exists, take screenshot
        if driver:
            try:
                # Get test name
                test_name = item.name
                # Create timestamp for screenshot filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                # Create screenshot filename
                screenshot_name = f"{test_name}_{timestamp}_FAILED"
                
                # Save screenshot to file
                Config.ensure_directories()
                screenshot_path = Config.SCREENSHOTS_DIR / f"{screenshot_name}.png"
                driver.save_screenshot(str(screenshot_path))
                
                # Attach to Allure report (for beautiful HTML reports)
                allure.attach(
                    # Get screenshot as PNG image data
                    driver.get_screenshot_as_png(),
                    # Name shown in Allure report
                    name=screenshot_name,
                    # Tell Allure this is a PNG image
                    attachment_type=allure.attachment_type.PNG
                )
                
                # Log that screenshot was saved
                logger.error(f"Test failed: {test_name}. Screenshot saved: {screenshot_name}")
                
            except Exception as e:
                # If screenshot fails, log error but don't crash
                logger.error(f"Failed to take screenshot: {str(e)}")


def pytest_configure(config):
    """
    Configure pytest with custom markers
    
    This is a PYTEST HOOK - pytest calls this when it starts.
    It registers custom markers that can be used to tag tests.
    Markers let you run specific groups of tests.
    
    Example: pytest -m smoke (runs only tests marked with @pytest.mark.smoke)
    
    Args:
        config: Pytest configuration object
    """
    # Register "smoke" marker - for quick smoke tests
    config.addinivalue_line(
        "markers", "smoke: Mark test as smoke test"
    )
    # Register "regression" marker - for full regression suite
    config.addinivalue_line(
        "markers", "regression: Mark test as regression test"
    )
    # Register "critical" marker - for critical path tests
    config.addinivalue_line(
        "markers", "critical: Mark test as critical path test"
    )


@pytest.fixture(scope="session", autouse=True)
# scope="session" = run once for entire test session
# autouse=True = automatically run (don't need to request it)
def test_execution_logger():
    """
    Log test execution start and end, and cleanup temp files
    
    This fixture runs automatically at the start and end of all tests.
    It logs when tests start and finish, and cleans up temporary files.
    Since it's session scope, it only runs once (not before each test).
    """
    # Log that test execution is starting
    logger.info("=" * 80)
    logger.info("TEST EXECUTION STARTED")
    logger.info("=" * 80)
    
    # YIELD = let all tests run, then do cleanup after
    yield
    
    # Clean up temp credentials unless user requested persistence across runs
    # Check environment variable KEEP_TEMP_CREDS
    keep = os.getenv("KEEP_TEMP_CREDS", "true").lower()
    # If user doesn't want to keep credentials, delete them
    if keep not in ("1", "true", "yes"):
        Config.clear_temp_credentials()
    
    # Log that test execution is complete
    logger.info("=" * 80)
    logger.info("TEST EXECUTION COMPLETED")
    logger.info("=" * 80)