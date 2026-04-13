"""
Confidence Zone Classifier
Maps ML probability scores to confidence zones
"""
from enum import Enum
import logging
from config.settings import config

logger = logging.getLogger(__name__)


class ConfidenceZone(Enum):
    """Confidence zone enumeration"""
    HIGH = "HIGH_CONFIDENCE"
    MEDIUM = "MEDIUM_CONFIDENCE"
    LOW = "LOW_CONFIDENCE"


class ConfidenceZoneClassifier:
    """Classify ML confidence scores into categorical zones"""
    
    def __init__(self):
        self.high_threshold = config.HIGH_CONFIDENCE_THRESHOLD
        self.medium_threshold = config.MEDIUM_CONFIDENCE_THRESHOLD
    
    def classify(self, probability_score):
        """
        Classify probability score into confidence zone
        
        Args:
            probability_score: Float between 0 and 1
            
        Returns:
            ConfidenceZone enum value
        """
        if not 0 <= probability_score <= 1:
            logger.warning(f"Invalid probability score: {probability_score}")
            return ConfidenceZone.LOW
        
        if probability_score >= self.high_threshold:
            logger.debug(f"Probability {probability_score} classified as HIGH_CONFIDENCE")
            return ConfidenceZone.HIGH
        elif probability_score >= self.medium_threshold:
            logger.debug(f"Probability {probability_score} classified as MEDIUM_CONFIDENCE")
            return ConfidenceZone.MEDIUM
        else:
            logger.debug(f"Probability {probability_score} classified as LOW_CONFIDENCE")
            return ConfidenceZone.LOW
    
    def classify_string(self, probability_score):
        """
        Classify and return string representation
        
        Args:
            probability_score: Float between 0 and 1
            
        Returns:
            String representation of confidence zone
        """
        return self.classify(probability_score).value
    
    @staticmethod
    def get_threshold_info():
        """Get threshold information"""
        return {
            'high_threshold': config.HIGH_CONFIDENCE_THRESHOLD,
            'medium_threshold': config.MEDIUM_CONFIDENCE_THRESHOLD,
            'high_range': f">= {config.HIGH_CONFIDENCE_THRESHOLD}",
            'medium_range': f"{config.MEDIUM_CONFIDENCE_THRESHOLD} - {config.HIGH_CONFIDENCE_THRESHOLD - 0.01}",
            'low_range': f"< {config.MEDIUM_CONFIDENCE_THRESHOLD}"
        }
