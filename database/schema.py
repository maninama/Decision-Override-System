"""
Database Schema Initialization
Creates all required tables for the ML Decision Override System
"""
import mysql.connector
import logging
from config.settings import config

logger = logging.getLogger(__name__)


def create_schema():
    """Create all database tables"""
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME
        )
        cursor = connection.cursor()
        
        # Create transaction_events table
        create_transaction_events = """
        CREATE TABLE IF NOT EXISTS transaction_events (
            transaction_id VARCHAR(50) PRIMARY KEY,
            user_id VARCHAR(50) NOT NULL,
            transaction_amount DECIMAL(10, 2) NOT NULL,
            frequency_last_24h INT NOT NULL,
            historical_success_rate DECIMAL(5, 4) NOT NULL,
            anomaly_score DECIMAL(5, 4) NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_user_timestamp (user_id, timestamp),
            INDEX idx_timestamp (timestamp)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
        
        # Create decision_logs table
        create_decision_logs = """
        CREATE TABLE IF NOT EXISTS decision_logs (
            decision_id VARCHAR(50) PRIMARY KEY,
            transaction_id VARCHAR(50) NOT NULL,
            ml_prediction VARCHAR(20) NOT NULL,
            ml_confidence DECIMAL(5, 4) NOT NULL,
            confidence_zone VARCHAR(20) NOT NULL,
            risk_level VARCHAR(20) NOT NULL,
            final_decision VARCHAR(30) NOT NULL,
            override_reason LONGTEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transaction_id) REFERENCES transaction_events(transaction_id),
            INDEX idx_transaction_created (transaction_id, created_at),
            INDEX idx_user_decision (decision_id, created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
        
        # Create human_review_flags table
        create_human_review = """
        CREATE TABLE IF NOT EXISTS human_review_flags (
            review_id VARCHAR(50) PRIMARY KEY,
            decision_id VARCHAR(50) NOT NULL,
            assigned_reviewer VARCHAR(50),
            review_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
            reviewer_notes LONGTEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reviewed_at TIMESTAMP NULL,
            FOREIGN KEY (decision_id) REFERENCES decision_logs(decision_id),
            INDEX idx_decision_status (decision_id, review_status),
            INDEX idx_status (review_status),
            INDEX idx_created (created_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
        
        # Execute table creation
        cursor.execute(create_transaction_events)
        logger.info("Created transaction_events table")
        
        cursor.execute(create_decision_logs)
        logger.info("Created decision_logs table")
        
        cursor.execute(create_human_review)
        logger.info("Created human_review_flags table")
        
        connection.commit()
        logger.info("Database schema created successfully")
        
    except mysql.connector.Error as err:
        logger.error(f"Error creating schema: {err}")
        raise
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


def drop_schema():
    """Drop all tables (for testing/cleanup)"""
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME
        )
        cursor = connection.cursor()
        
        # Drop tables in correct order (foreign keys first)
        tables = ['human_review_flags', 'decision_logs', 'transaction_events']
        
        for table in tables:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            logger.info(f"Dropped {table} table")
        
        connection.commit()
        logger.info("Database schema dropped successfully")
        
    except mysql.connector.Error as err:
        logger.error(f"Error dropping schema: {err}")
        raise
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


if __name__ == "__main__":
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) > 1 and sys.argv[1] == "--drop":
        drop_schema()
    else:
        create_schema()
