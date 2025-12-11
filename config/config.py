"""
Configuration Management for ParaBank Test Automation

This file contains all the configuration settings for the test automation project.
Configuration means "settings" - things like URLs, timeouts, file paths, etc.
Instead of hardcoding these values throughout the code, we put them all here.
This makes it easy to change settings in one place.
"""
# Import os - used to read environment variables (settings from system)
import os
# Import json - used to read/write JSON files (for saving credentials)
import json
# Import Path - used to work with file paths (better than strings)
from pathlib import Path
# Import tempfile - used to create temporary files safely
import tempfile
# Import time - used for delays and timeouts
import time

class Config:
    """
    Central configuration management
    
    This is a CLASS that holds all configuration settings.
    It uses @classmethod which means you can use it without creating an object.
    Example: Config.BASE_URL (not Config().BASE_URL)
    
    All settings are stored as class variables (shared by all code).
    """
    
    # BASE PATHS - These define where files are stored on your computer
    
    # BASE_DIR = the root folder of this project
    # Path(__file__) = path to this config.py file
    # .parent = go up one folder (from config/ to project root)
    # .parent.parent = go up two folders (if config.py was in config/subfolder/)
    BASE_DIR = Path(__file__).parent.parent
    
    # REPORTS_DIR = folder where test reports are saved
    # BASE_DIR / "reports" = project_root/reports/
    REPORTS_DIR = BASE_DIR / "reports"
    
    # SCREENSHOTS_DIR = folder where screenshots are saved
    # REPORTS_DIR / "screenshots" = project_root/reports/screenshots/
    SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
    
    # LOGS_DIR = folder where log files are saved
    # BASE_DIR / "logs" = project_root/logs/
    LOGS_DIR = BASE_DIR / "logs"
    
    # APPLICATION URL - The website we're testing
    
    # BASE_URL = the main website address for ParaBank
    BASE_URL = "https://parabank.parasoft.com/parabank"
    
    # BROWSER SETTINGS - How to run the browser
    
    # BROWSER = which browser to use (chrome, firefox, or edge)
    # os.getenv("BROWSER", "chrome") means:
    #   - Check if environment variable "BROWSER" is set
    #   - If yes, use that value
    #   - If no, use "chrome" as default
    BROWSER = os.getenv("BROWSER", "chrome")  # chrome, firefox, edge
    
    # HEADLESS = run browser without showing window (faster, but can't see what's happening)
    # os.getenv("HEADLESS", "false") = get environment variable, default to "false"
    # .lower() == "true" = convert to lowercase and check if equals "true"
    # So if HEADLESS="true" or "TRUE", this becomes True (boolean)
    HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
    
    # IMPLICIT_WAIT = how long Selenium waits for elements (in seconds)
    # Implicit wait = automatically wait this long before giving up
    IMPLICIT_WAIT = 5
    
    # EXPLICIT_WAIT = how long to wait when we explicitly tell Selenium to wait
    # Explicit wait = we tell Selenium "wait up to 10 seconds for this element"
    EXPLICIT_WAIT = 10
    
    # PAGE_LOAD_TIMEOUT = how long to wait for a page to load (in seconds)
    PAGE_LOAD_TIMEOUT = 15
    
    # SCREENSHOT SETTINGS
    
    # SCREENSHOT_ON_FAILURE = take screenshot when test fails (True/False)
    SCREENSHOT_ON_FAILURE = True
    
    # RETRY SETTINGS - How many times to retry if something fails
    
    # MAX_RETRY_ATTEMPTS = maximum number of times to retry an action
    MAX_RETRY_ATTEMPTS = 3
    
    # RETRY_DELAY = how long to wait (in seconds) before retrying
    RETRY_DELAY = 2
    
    # TEST DATA - Default values for test data
    
    # DEFAULT_USERNAME_PREFIX = prefix for automatically generated usernames
    DEFAULT_USERNAME_PREFIX = "testuser"
    
    # DEFAULT_PASSWORD = default password for test accounts
    DEFAULT_PASSWORD = "Test@123"
    
    # TEMP_CREDS_FILE = file path where we save temporary credentials (username/password)
    # This allows tests to share credentials (one test registers, others can use same account)
    TEMP_CREDS_FILE = BASE_DIR / "config" / "temp_credentials.json"
    
    # TEMP_CREDS_LOCK = file used as a "lock" to prevent multiple tests from creating accounts at same time
    # Lock file = a way to coordinate between multiple test processes
    TEMP_CREDS_LOCK = BASE_DIR / "config" / "temp_credentials.lock"
    
    @classmethod
    # @classmethod means this method belongs to the class, not an instance
    # You call it like: Config.ensure_directories() (not Config().ensure_directories())
    def ensure_directories(cls):
        """
        Create necessary directories if they don't exist
        
        This method creates all the folders we need (reports, screenshots, logs).
        It's safe to call multiple times - if folders already exist, nothing happens.
        """
        # Create reports directory (and parent directories if needed)
        # parents=True = create parent folders if they don't exist
        # exist_ok=True = don't error if folder already exists
        cls.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        # Create screenshots directory
        cls.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        # Create logs directory
        cls.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def save_temp_credentials(cls, credentials):
        """
        Save credentials to temporary file
        
        This method saves username/password to a file so other tests can use them.
        It uses "atomic write" - writes to temp file first, then renames it.
        This prevents file corruption if multiple tests try to write at the same time.
        
        Args:
            credentials: Dictionary containing username, password, and other user data
        """
        # Write atomically to avoid partial writes when multiple workers run
        # mkstemp creates a temporary file and returns file descriptor and path
        # dir=str(...) = create temp file in the same folder as the target file
        tmp_fd, tmp_path = tempfile.mkstemp(dir=str(cls.TEMP_CREDS_FILE.parent))
        try:
            # os.fdopen converts file descriptor to a file object we can write to
            # 'w' = write mode
            with os.fdopen(tmp_fd, 'w') as f:
                # json.dump writes the dictionary as JSON to the file
                json.dump(credentials, f)
            # Atomic replace - rename temp file to final file
            # This is "atomic" because rename is a single operation (can't be interrupted)
            os.replace(tmp_path, str(cls.TEMP_CREDS_FILE))
        finally:
            # Ensure temporary file removed if something failed
            # finally block always runs, even if there's an error
            try:
                # Check if temp file still exists
                if os.path.exists(tmp_path):
                    # Remove it
                    os.remove(tmp_path)
            except Exception:
                # If removal fails, ignore it (not critical)
                pass
    
    @classmethod
    def load_temp_credentials(cls):
        """
        Load credentials from temporary file
        
        This method reads the saved credentials from the file.
        Other tests can use this to get the username/password from a previous test.
        
        Returns:
            Dictionary with credentials if file exists, None if file doesn't exist
        """
        try:
            # Check if credentials file exists
            if not cls.TEMP_CREDS_FILE.exists():
                # File doesn't exist, return None
                return None
            # Open file in read mode
            with open(cls.TEMP_CREDS_FILE, 'r') as f:
                # json.load reads JSON from file and converts to dictionary
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # If file not found or JSON is invalid, return None
            return None
    
    @classmethod
    def clear_temp_credentials(cls):
        """
        Clear temporary credentials file
        
        This method deletes the credentials file.
        Useful for cleanup after tests are done.
        """
        # Check if file exists
        if cls.TEMP_CREDS_FILE.exists():
            # unlink() deletes the file
            cls.TEMP_CREDS_FILE.unlink()

    @classmethod
    def acquire_temp_creds_lock(cls, timeout=30, poll_interval=0.5):
        """
        Acquire a simple file-based lock for writing temp credentials.
        
        This method creates a "lock file" to prevent multiple tests from
        creating accounts at the same time. Only one test can have the lock.
        
        Args:
            timeout: How long to wait for lock (in seconds, default 30)
            poll_interval: How often to check if lock is available (in seconds, default 0.5)
        
        Returns:
            True if lock acquired within timeout, False otherwise
        """
        # Record when we started trying to get the lock
        start = time.time()
        # Keep trying until timeout
        while True:
            try:
                # Use os.O_CREAT | os.O_EXCL to create the lock file atomically
                # O_CREAT = create file if it doesn't exist
                # O_EXCL = fail if file already exists (this is the "lock" part)
                # O_WRONLY = open for writing only
                # This will succeed only if file doesn't exist (lock is available)
                fd = os.open(str(cls.TEMP_CREDS_LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                # Close the file descriptor (we just needed to create the file)
                os.close(fd)
                # Lock acquired! Return True
                return True
            except FileExistsError:
                # Lock already exists (another test has it)
                # Check if we've exceeded the timeout
                if time.time() - start >= timeout:
                    # Timeout exceeded, return False (couldn't get lock)
                    return False
                # Wait a bit before trying again
                time.sleep(poll_interval)

    @classmethod
    def release_temp_creds_lock(cls):
        """
        Release the simple file-based lock
        
        This method deletes the lock file, allowing other tests to acquire the lock.
        Should be called after finishing work that required the lock.
        """
        try:
            # Check if lock file exists
            if cls.TEMP_CREDS_LOCK.exists():
                # Delete the lock file (unlock)
                cls.TEMP_CREDS_LOCK.unlink()
        except Exception:
            # If deletion fails, ignore it (not critical)
            pass
