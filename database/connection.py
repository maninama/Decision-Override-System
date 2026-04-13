"""
Database Module
Handles MySQL database connections and operations
"""
import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
import logging
from config.settings import config

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Database connection pool manager"""
    
    _pool = None
    
    @classmethod
    def initialize_pool(cls):
        """Initialize connection pool"""
        if cls._pool is None:
            try:
                cls._pool = pooling.MySQLConnectionPool(
                    pool_name="ml_decision_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=config.DB_HOST,
                    port=config.DB_PORT,
                    user=config.DB_USER,
                    password=config.DB_PASSWORD,
                    database=config.DB_NAME,
                    autocommit=True
                )
                logger.info("Database connection pool initialized successfully")
            except mysql.connector.Error as err:
                logger.error(f"Error initializing connection pool: {err}")
                raise
    
    @classmethod
    @contextmanager
    def get_connection(cls):
        """Get connection from pool with context manager"""
        if cls._pool is None:
            cls.initialize_pool()
        
        connection = None
        try:
            connection = cls._pool.get_connection()
            yield connection
        except mysql.connector.Error as err:
            logger.error(f"Database connection error: {err}")
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()


class Database:
    """Database operations handler"""
    
    @staticmethod
    def execute_query(query, params=None, fetch_one=False, fetch_all=False):
        """Execute query with parameterized statements to prevent SQL injection"""
        try:
            with DatabaseConnection.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                if fetch_one:
                    result = cursor.fetchone()
                elif fetch_all:
                    result = cursor.fetchall()
                else:
                    result = None
                
                cursor.close()
                return result
        except mysql.connector.Error as err:
            logger.error(f"Query execution error: {err}, Query: {query}")
            raise
    
    @staticmethod
    def insert_transaction_event(transaction_data):
        """Insert transaction event into transaction_events table"""
        query = """
            INSERT INTO transaction_events 
            (transaction_id, user_id, transaction_amount, frequency_last_24h, 
             historical_success_rate, anomaly_score, timestamp)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """
        
        params = (
            transaction_data['transaction_id'],
            transaction_data['user_id'],
            transaction_data['transaction_amount'],
            transaction_data['frequency_last_24h'],
            transaction_data['historical_success_rate'],
            transaction_data['anomaly_score']
        )
        
        Database.execute_query(query, params)
        logger.info(f"Transaction {transaction_data['transaction_id']} inserted successfully")
    
    @staticmethod
    def insert_decision_log(decision_data):
        """Insert decision log into decision_logs table"""
        query = """
            INSERT INTO decision_logs
            (decision_id, transaction_id, ml_prediction, ml_confidence, 
             confidence_zone, risk_level, final_decision, override_reason, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """
        
        params = (
            decision_data['decision_id'],
            decision_data['transaction_id'],
            decision_data['ml_prediction'],
            decision_data['ml_confidence'],
            decision_data['confidence_zone'],
            decision_data['risk_level'],
            decision_data['final_decision'],
            decision_data['override_reason']
        )
        
        Database.execute_query(query, params)
        logger.info(f"Decision {decision_data['decision_id']} logged successfully")
    
    @staticmethod
    def insert_human_review_flag(review_data):
        """Insert human review flag"""
        query = """
            INSERT INTO human_review_flags
            (review_id, decision_id, assigned_reviewer, review_status)
            VALUES (%s, %s, %s, %s)
        """
        
        params = (
            review_data['review_id'],
            review_data['decision_id'],
            review_data.get('assigned_reviewer', 'UNASSIGNED'),
            review_data.get('review_status', 'PENDING')
        )
        
        Database.execute_query(query, params)
        logger.info(f"Review flag {review_data['review_id']} created successfully")
    
    @staticmethod
    def get_transaction_by_id(transaction_id):
        """Get transaction event by ID"""
        query = "SELECT * FROM transaction_events WHERE transaction_id = %s"
        return Database.execute_query(query, (transaction_id,), fetch_one=True)
    
    @staticmethod
    def get_decision_by_id(decision_id):
        """Get decision log by ID"""
        query = "SELECT * FROM decision_logs WHERE decision_id = %s"
        return Database.execute_query(query, (decision_id,), fetch_one=True)
    
    @staticmethod
    def get_pending_reviews():
        """Get all pending human reviews"""
        query = "SELECT * FROM human_review_flags WHERE review_status = 'PENDING' ORDER BY created_at"
        return Database.execute_query(query, fetch_all=True)
    
    @staticmethod
    def get_user_transactions(user_id, limit=100):
        """Get all transactions for a user"""
        query = "SELECT * FROM transaction_events WHERE user_id = %s ORDER BY timestamp DESC LIMIT %s"
        return Database.execute_query(query, (user_id, limit), fetch_all=True)
    
    @staticmethod
    def update_review_status(review_id, status, reviewer_id=None, notes=None):
        """Update human review status"""
        if reviewer_id and notes:
            query = """
                UPDATE human_review_flags 
                SET review_status = %s, assigned_reviewer = %s, reviewer_notes = %s, reviewed_at = NOW()
                WHERE review_id = %s
            """
            params = (status, reviewer_id, notes, review_id)
        else:
            query = "UPDATE human_review_flags SET review_status = %s WHERE review_id = %s"
            params = (status, review_id)
        
        Database.execute_query(query, params)
        logger.info(f"Review {review_id} updated to status {status}")
