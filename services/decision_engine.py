"""
Decision Override Logic Engine
Core control layer that synthesizes confidence and risk to determine final decisions
"""
from enum import Enum
import logging
from services.confidence_classifier import ConfidenceZone, ConfidenceZoneClassifier
from services.risk_analyzer import RiskLevel

logger = logging.getLogger(__name__)


class FinalDecision(Enum):
    """Final decision enumeration"""
    AUTO_APPROVE = "AUTO_APPROVE"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    AUTO_REJECT = "AUTO_REJECT"


class DecisionOverrideEngine:
    """
    Decision Override Logic Engine
    Synthesizes ML confidence and risk assessment to determine final decisions
    """
    
    # Decision Matrix: Maps (risk_level, confidence_zone) to final decision
    DECISION_MATRIX = {
        RiskLevel.LOW: {
            ConfidenceZone.HIGH: FinalDecision.AUTO_APPROVE,
            ConfidenceZone.MEDIUM: FinalDecision.MANUAL_REVIEW,
            ConfidenceZone.LOW: FinalDecision.AUTO_REJECT,
        },
        RiskLevel.MEDIUM: {
            ConfidenceZone.HIGH: FinalDecision.MANUAL_REVIEW,
            ConfidenceZone.MEDIUM: FinalDecision.MANUAL_REVIEW,
            ConfidenceZone.LOW: FinalDecision.AUTO_REJECT,
        },
        RiskLevel.HIGH: {
            ConfidenceZone.HIGH: FinalDecision.MANUAL_REVIEW,
            ConfidenceZone.MEDIUM: FinalDecision.AUTO_REJECT,
            ConfidenceZone.LOW: FinalDecision.AUTO_REJECT,
        }
    }
    
    def __init__(self):
        self.confidence_classifier = ConfidenceZoneClassifier()
    
    def evaluate_decision(self, ml_prediction, ml_confidence, 
                         overall_risk, confidence_zone):
        """
        Apply decision matrix to determine final decision
        
        Args:
            ml_prediction: ML model prediction ('ALLOW' or 'REJECT')
            ml_confidence: Probability score from ML model
            overall_risk: Overall RiskLevel
            confidence_zone: ConfidenceZone
            
        Returns:
            FinalDecision enum
        """
        final_decision = self.DECISION_MATRIX[overall_risk][confidence_zone]
        
        logger.info(f"Decision Matrix Applied: "
                   f"Risk={overall_risk.value}, Confidence={confidence_zone.value} "
                   f"=> Decision={final_decision.value}")
        
        return final_decision
    
    def should_escalate_to_manual_review(self, final_decision):
        """Check if decision should be escalated to human review"""
        return final_decision == FinalDecision.MANUAL_REVIEW
    
    def should_auto_approve(self, final_decision):
        """Check if decision is auto-approved"""
        return final_decision == FinalDecision.AUTO_APPROVE
    
    def should_auto_reject(self, final_decision):
        """Check if decision is auto-rejected"""
        return final_decision == FinalDecision.AUTO_REJECT
    
    @staticmethod
    def get_decision_matrix():
        """Get the decision matrix for documentation"""
        matrix = {}
        for risk in RiskLevel:
            matrix[risk.value] = {}
            for confidence in ConfidenceZone:
                decision = DecisionOverrideEngine.DECISION_MATRIX[risk][confidence]
                matrix[risk.value][confidence.value] = decision.value
        return matrix


class DecisionExplanationGenerator:
    """Generate human-readable explanations for decisions"""
    
    def __init__(self):
        self.confidence_classifier = ConfidenceZoneClassifier()
    
    def generate_explanation(self, ml_prediction, ml_confidence, 
                            confidence_zone, overall_risk, final_decision,
                            individual_risks, transaction_data):
        """
        Generate structured explanation for decision
        
        Args:
            ml_prediction: ML model prediction
            ml_confidence: Probability score
            confidence_zone: Confidence zone
            overall_risk: Overall risk level
            final_decision: Final decision made
            individual_risks: Dictionary of individual risk dimensions
            transaction_data: Original transaction data
            
        Returns:
            List of explanation reasons
        """
        reasons = []
        
        # Confidence-based reasons
        if confidence_zone == ConfidenceZone.LOW:
            reasons.append(f"Low confidence score ({ml_confidence:.2f}) requires additional validation")
        elif confidence_zone == ConfidenceZone.MEDIUM:
            reasons.append(f"Medium confidence score ({ml_confidence:.2f}) requires additional validation")
        
        # Risk-based reasons
        if overall_risk == RiskLevel.HIGH:
            if individual_risks.get('amount_risk') == 'HIGH':
                reasons.append(f"High transaction value (₹{transaction_data['transaction_amount']:,.0f}) "
                             f"exceeds safe threshold")
            if individual_risks.get('anomaly_risk') == 'HIGH':
                reasons.append(f"Unusual activity spike detected "
                             f"({transaction_data['frequency_last_24h']} transactions in 24 hours)")
            if individual_risks.get('reliability_risk') == 'HIGH':
                reasons.append(f"Low user reliability score "
                             f"({transaction_data['historical_success_rate']:.2%} success rate)")
        elif overall_risk == RiskLevel.MEDIUM:
            if individual_risks.get('amount_risk') == 'MEDIUM':
                reasons.append(f"Medium transaction value (₹{transaction_data['transaction_amount']:,.0f}) "
                             f"warrants review")
            if individual_risks.get('anomaly_risk') == 'MEDIUM':
                reasons.append(f"Moderate activity spike detected "
                             f"({transaction_data['frequency_last_24h']} transactions in 24 hours)")
            if individual_risks.get('reliability_risk') == 'MEDIUM':
                reasons.append(f"Moderate user reliability score "
                             f"({transaction_data['historical_success_rate']:.2%} success rate)")
        
        # Decision-specific reasons
        if final_decision == FinalDecision.MANUAL_REVIEW:
            reasons.append("Case escalated to manual review for expert judgment")
        elif final_decision == FinalDecision.AUTO_REJECT:
            reasons.append("Risk factors and confidence levels warrant automatic rejection")
        
        # ML disagreement reason (if applicable)
        if (ml_prediction == 'ALLOW' and final_decision == FinalDecision.AUTO_REJECT) or \
           (ml_prediction == 'ALLOW' and final_decision == FinalDecision.MANUAL_REVIEW):
            reasons.append("System override: ML prediction contradicted by risk assessment")
        
        # Ensure at least one reason
        if not reasons:
            if final_decision == FinalDecision.AUTO_APPROVE:
                reasons.append("All risk factors within acceptable threshold - automatic approval granted")
        
        logger.info(f"Explanation generated with {len(reasons)} factors")
        
        return reasons
