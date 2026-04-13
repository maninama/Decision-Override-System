"""
Risk Analysis Engine
Evaluates transaction risk across multiple dimensions
"""
from enum import Enum
import logging
from config.settings import config

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class RiskAnalysisEngine:
    """Analyze transaction risk across multiple dimensions"""
    
    def __init__(self):
        # Transaction amount thresholds
        self.high_amount = config.HIGH_TRANSACTION_AMOUNT
        self.medium_amount = config.MEDIUM_TRANSACTION_AMOUNT
        
        # Frequency thresholds (transactions in 24 hours)
        self.high_frequency = config.HIGH_TRANSACTION_FREQUENCY
        self.medium_frequency = config.MEDIUM_TRANSACTION_FREQUENCY
        
        # Historical success rate thresholds
        self.high_success_rate = config.HIGH_SUCCESS_RATE
        self.medium_success_rate = config.MEDIUM_SUCCESS_RATE
    
    def evaluate_amount_risk(self, transaction_amount):
        """
        Evaluate risk based on transaction amount
        
        Args:
            transaction_amount: Transaction amount in rupees
            
        Returns:
            RiskLevel enum
        """
        if transaction_amount >= self.high_amount:
            logger.debug(f"Amount {transaction_amount} classified as HIGH_RISK")
            return RiskLevel.HIGH
        elif transaction_amount >= self.medium_amount:
            logger.debug(f"Amount {transaction_amount} classified as MEDIUM_RISK")
            return RiskLevel.MEDIUM
        else:
            logger.debug(f"Amount {transaction_amount} classified as LOW_RISK")
            return RiskLevel.LOW
    
    def evaluate_anomaly_risk(self, frequency_last_24h):
        """
        Evaluate risk based on behavioral anomaly (transaction frequency)
        
        Args:
            frequency_last_24h: Number of transactions in 24 hours
            
        Returns:
            RiskLevel enum
        """
        if frequency_last_24h >= self.high_frequency:
            logger.debug(f"Frequency {frequency_last_24h} classified as HIGH_RISK")
            return RiskLevel.HIGH
        elif frequency_last_24h >= self.medium_frequency:
            logger.debug(f"Frequency {frequency_last_24h} classified as MEDIUM_RISK")
            return RiskLevel.MEDIUM
        else:
            logger.debug(f"Frequency {frequency_last_24h} classified as LOW_RISK")
            return RiskLevel.LOW
    
    def evaluate_reliability_risk(self, historical_success_rate):
        """
        Evaluate risk based on user reliability (historical success rate)
        
        Args:
            historical_success_rate: Historical approval rate (0-1)
            
        Returns:
            RiskLevel enum
        """
        if historical_success_rate >= self.high_success_rate:
            logger.debug(f"Success rate {historical_success_rate} classified as LOW_RISK")
            return RiskLevel.LOW
        elif historical_success_rate >= self.medium_success_rate:
            logger.debug(f"Success rate {historical_success_rate} classified as MEDIUM_RISK")
            return RiskLevel.MEDIUM
        else:
            logger.debug(f"Success rate {historical_success_rate} classified as HIGH_RISK")
            return RiskLevel.HIGH
    
    def evaluate_overall_risk(self, transaction_data):
        """
        Evaluate overall risk using majority voting across three dimensions
        
        Args:
            transaction_data: Dictionary with transaction details
            
        Returns:
            Tuple of (overall_risk_level, individual_risks_dict)
        """
        amount_risk = self.evaluate_amount_risk(transaction_data['transaction_amount'])
        anomaly_risk = self.evaluate_anomaly_risk(transaction_data['frequency_last_24h'])
        reliability_risk = self.evaluate_reliability_risk(transaction_data['historical_success_rate'])
        
        # Majority voting
        risk_counts = {
            RiskLevel.LOW: sum(1 for r in [amount_risk, anomaly_risk, reliability_risk] if r == RiskLevel.LOW),
            RiskLevel.MEDIUM: sum(1 for r in [amount_risk, anomaly_risk, reliability_risk] if r == RiskLevel.MEDIUM),
            RiskLevel.HIGH: sum(1 for r in [amount_risk, anomaly_risk, reliability_risk] if r == RiskLevel.HIGH)
        }
        
        # Get majority risk level
        overall_risk = max(risk_counts.keys(), key=lambda k: risk_counts[k])
        
        logger.info(f"Risk evaluation - Amount: {amount_risk.value}, "
                   f"Anomaly: {anomaly_risk.value}, Reliability: {reliability_risk.value} "
                   f"=> Overall: {overall_risk.value}")
        
        return overall_risk, {
            'amount_risk': amount_risk.value,
            'anomaly_risk': anomaly_risk.value,
            'reliability_risk': reliability_risk.value
        }
    
    @staticmethod
    def get_threshold_info():
        """Get threshold information for documentation"""
        return {
            'amount_thresholds': {
                'high': config.HIGH_TRANSACTION_AMOUNT,
                'medium': config.MEDIUM_TRANSACTION_AMOUNT
            },
            'frequency_thresholds': {
                'high': config.HIGH_TRANSACTION_FREQUENCY,
                'medium': config.MEDIUM_TRANSACTION_FREQUENCY
            },
            'success_rate_thresholds': {
                'high': config.HIGH_SUCCESS_RATE,
                'medium': config.MEDIUM_SUCCESS_RATE
            }
        }
