"""
Configuration Module
Loads and manages environment variables and application settings
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""
    
    # Database Configuration
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "ml_decision_system")
    
    # Application Configuration
    APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT = int(os.getenv("APP_PORT", 8000))
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # Model Configuration
    MODEL_PATH = os.getenv("MODEL_PATH", "./models/model.pkl")
    LOG_PATH = os.getenv("LOG_PATH", "./logs/")
    
    # API Configuration
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", 30))
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", 4))
    
    # Decision Engine Thresholds
    HIGH_CONFIDENCE_THRESHOLD = float(os.getenv("HIGH_CONFIDENCE_THRESHOLD", 0.80))
    MEDIUM_CONFIDENCE_THRESHOLD = float(os.getenv("MEDIUM_CONFIDENCE_THRESHOLD", 0.55))
    
    # Transaction Amount Thresholds (in rupees)
    HIGH_TRANSACTION_AMOUNT = float(os.getenv("HIGH_TRANSACTION_AMOUNT", 50000))
    MEDIUM_TRANSACTION_AMOUNT = float(os.getenv("MEDIUM_TRANSACTION_AMOUNT", 25000))
    
    # Transaction Frequency Thresholds
    HIGH_TRANSACTION_FREQUENCY = int(os.getenv("HIGH_TRANSACTION_FREQUENCY", 10))
    MEDIUM_TRANSACTION_FREQUENCY = int(os.getenv("MEDIUM_TRANSACTION_FREQUENCY", 5))
    
    # User Reliability Thresholds
    HIGH_SUCCESS_RATE = float(os.getenv("HIGH_SUCCESS_RATE", 0.85))
    MEDIUM_SUCCESS_RATE = float(os.getenv("MEDIUM_SUCCESS_RATE", 0.60))


class DevelopmentConfig(Config):
    """Development configuration"""
    ENVIRONMENT = "development"
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    ENVIRONMENT = "production"
    DEBUG = False


class TestingConfig(Config):
    """Testing configuration"""
    ENVIRONMENT = "testing"
    DEBUG = True
    DB_NAME = "ml_decision_system_test"


def get_config(environment=None):
    """Factory function to get appropriate config class"""
    if environment is None:
        environment = os.getenv("ENVIRONMENT", "development")
    
    config_map = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig
    }
    
    return config_map.get(environment, DevelopmentConfig)


config = get_config()
