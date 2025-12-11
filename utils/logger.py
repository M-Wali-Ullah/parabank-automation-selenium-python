"""
Custom logging configuration

This file sets up logging for the entire test automation project.
Logging means recording what happens during test execution (like a diary).
Logs help debug problems and understand what the tests did.

We use the 'loguru' library which is easier to use than Python's built-in logging.
"""
# Import sys - used to access stdout (console output)
import sys
# Import logger from loguru - a better logging library
from loguru import logger
# Import Config - to get paths for log files
from config.config import Config

# Remove default logger
# loguru has a default logger that writes to console
# We remove it so we can set up our own custom loggers
logger.remove()

# Configure file logging
# First, make sure the logs directory exists
Config.ensure_directories()
# Add a file logger - writes logs to a file
logger.add(
    # Path to log file - logs/test_execution.log
    Config.LOGS_DIR / "test_execution.log",
    # rotation="10 MB" = when log file reaches 10 MB, create a new file
    # This prevents log files from getting too large
    rotation="10 MB",
    # retention="30 days" = keep log files for 30 days, then delete old ones
    # This prevents disk from filling up with old logs
    retention="30 days",
    # level="DEBUG" = log everything (DEBUG, INFO, WARNING, ERROR)
    # DEBUG is the most detailed level (shows everything)
    level="DEBUG",
    # format = how to format each log message
    # {time:YYYY-MM-DD HH:mm:ss} = timestamp in readable format
    # {level: <8} = log level (INFO, ERROR, etc.) left-aligned in 8 characters
    # {name}:{function}:{line} = which file, function, and line number
    # {message} = the actual log message
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}"
)

# Configure console logging
# Add a console logger - writes logs to the terminal/console
logger.add(
    # sys.stdout = write to console/terminal
    sys.stdout,
    # level="INFO" = only show INFO, WARNING, ERROR (not DEBUG)
    # This keeps console output clean (not too detailed)
    level="INFO",
    # format = how to format console messages (with colors!)
    # <green> = green text color
    # <level> = color based on log level (red for ERROR, yellow for WARNING, etc.)
    # <cyan> = cyan (light blue) text color
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"
)

def get_logger(name):
    """
    Get logger instance with specific name
    
    This function creates a logger with a specific name.
    The name is usually the module (file) name, like "pages.login_page".
    This helps identify which file generated each log message.
    
    Args:
        name: Name for the logger (usually __name__ from the calling module)
    
    Returns:
        Logger instance that can be used to log messages
    
    Example:
        logger = get_logger(__name__)
        logger.info("This is a log message")
    """
    # logger.bind(name=name) creates a logger with the specified name
    # All messages from this logger will show this name in the log
    return logger.bind(name=name)
