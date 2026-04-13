"""
Logging Configuration
Configures logging for the application
"""
import logging
import logging.handlers
import os
from config.settings import config


def setup_logging():
    """Setup logging configuration"""
    
    # Create logs directory if it doesn't exist
    os.makedirs(config.LOG_PATH, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG if config.DEBUG else logging.INFO)
    
    # Format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if config.DEBUG else logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.handlers.RotatingFileHandler(
        os.path.join(config.LOG_PATH, 'app.log'),
        maxBytes=10485760,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Decision logs file handler
    decision_handler = logging.handlers.RotatingFileHandler(
        os.path.join(config.LOG_PATH, 'decisions.log'),
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    decision_handler.setLevel(logging.INFO)
    decision_handler.setFormatter(formatter)
    
    decision_logger = logging.getLogger('decision')
    decision_logger.addHandler(decision_handler)
    
    return logger
