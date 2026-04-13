"""
Decision Processor
Orchestrates the complete decision pipeline
"""
import logging
import uuid
from datetime import datetime
from models.loader import get_model_loader
from services.confidence_classifier import ConfidenceZoneClassifier
from services.risk_analyzer import RiskAnalysisEngine
from services.decision_engine import DecisionOverrideEngine, DecisionExplanationGenerator
from database.connection import Database

logger = logging.getLogger(__name__)


class DecisionProcessor:
    """
    Main decision processor that orchestrates the entire pipeline:
    ML Prediction → Confidence Classification → Risk Analysis → 
    Override Logic → Explanation Generation
    """
    
    def __init__(self):
        self.model_loader = get_model_loader()
        self.confidence_classifier = ConfidenceZoneClassifier()
        self.risk_analyzer = RiskAnalysisEngine()
        self.decision_engine = DecisionOverrideEngine()
        self.explanation_generator = DecisionExplanationGenerator()
    
    def process_transaction(self, transaction_data):
        """
        Process a transaction through the complete decision pipeline
        
        Args:
            transaction_data: Dictionary with transaction details
                - transaction_id: Unique transaction identifier
                - user_id: User account identifier
                - transaction_amount: Transaction value
                - frequency_last_24h: Transactions in 24 hours
                - historical_success_rate: User's historical approval rate
                - anomaly_score: Anomaly detection score
            
        Returns:
            Dictionary with complete decision details
        """
        logger.info(f"Processing transaction {transaction_data.get('transaction_id')}")
        
        try:
            # Step 1: Generate transaction ID if not provided
            transaction_id = transaction_data.get('transaction_id', f"TXN-{uuid.uuid4().hex[:12].upper()}")
            transaction_data['transaction_id'] = transaction_id
            
            # Step 2: Insert transaction event into database
            Database.insert_transaction_event(transaction_data)
            
            # Step 3: Get ML Prediction (Advisory Input)
            ml_output = self.model_loader.predict({
                'transaction_amount': transaction_data['transaction_amount'],
                'frequency_last_24h': transaction_data['frequency_last_24h'],
                'historical_success_rate': transaction_data['historical_success_rate'],
                'anomaly_score': transaction_data['anomaly_score']
            })
            
            ml_prediction = ml_output['prediction']
            ml_confidence = ml_output['probability']
            
            logger.info(f"ML Prediction: {ml_prediction} (confidence: {ml_confidence:.4f})")
            
            # Step 4: Classify Confidence Zone
            confidence_zone = self.confidence_classifier.classify(ml_confidence)
            
            # Step 5: Evaluate Risk
            overall_risk, individual_risks = self.risk_analyzer.evaluate_overall_risk(transaction_data)
            
            # Step 6: Apply Decision Override Logic
            final_decision = self.decision_engine.evaluate_decision(
                ml_prediction, ml_confidence, overall_risk, confidence_zone
            )
            
            # Step 7: Generate Explanation
            explanation_reasons = self.explanation_generator.generate_explanation(
                ml_prediction, ml_confidence, confidence_zone, overall_risk,
                final_decision, individual_risks, transaction_data
            )
            
            # Step 8: Create Decision Record
            decision_id = f"DEC-{datetime.now().strftime('%Y')}-{uuid.uuid4().hex[:5].upper()}"
            
            decision_data = {
                'decision_id': decision_id,
                'transaction_id': transaction_id,
                'ml_prediction': ml_prediction,
                'ml_confidence': ml_confidence,
                'confidence_zone': confidence_zone.value,
                'risk_level': overall_risk.value,
                'final_decision': final_decision.value,
                'override_reason': '\n'.join(explanation_reasons)
            }
            
            # Step 9: Insert Decision Log
            Database.insert_decision_log(decision_data)
            
            # Step 10: Handle Manual Review Cases
            if self.decision_engine.should_escalate_to_manual_review(final_decision):
                review_id = f"REV-{uuid.uuid4().hex[:8].upper()}"
                review_data = {
                    'review_id': review_id,
                    'decision_id': decision_id,
                    'assigned_reviewer': 'UNASSIGNED',
                    'review_status': 'PENDING'
                }
                Database.insert_human_review_flag(review_data)
                logger.info(f"Created human review flag {review_id}")
            
            # Step 11: Return Complete Decision Response
            response = {
                'decision_id': decision_id,
                'transaction_id': transaction_id,
                'final_decision': final_decision.value,
                'ml_prediction': ml_prediction,
                'ml_confidence': ml_confidence,
                'confidence_zone': confidence_zone.value,
                'risk_level': overall_risk.value,
                'individual_risks': individual_risks,
                'override_reason': explanation_reasons,
                'decision_path': 'ML_PREDICTION → CONFIDENCE_CLASSIFICATION → RISK_ANALYSIS → OVERRIDE_LOGIC → FINAL_DECISION',
                'timestamp': datetime.utcnow().isoformat() + 'Z'
            }
            
            logger.info(f"Transaction {transaction_id} processed successfully. "
                       f"Decision: {final_decision.value}")
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing transaction: {e}", exc_info=True)
            raise
    
    def get_decision_status(self, decision_id):
        """Get status of a decision"""
        try:
            decision = Database.get_decision_by_id(decision_id)
            if decision:
                return {
                    'found': True,
                    'decision': decision
                }
            else:
                return {
                    'found': False,
                    'message': f"Decision {decision_id} not found"
                }
        except Exception as e:
            logger.error(f"Error retrieving decision: {e}")
            raise
    
    def get_pending_reviews(self):
        """Get all pending human reviews"""
        try:
            reviews = Database.get_pending_reviews()
            return {
                'count': len(reviews) if reviews else 0,
                'reviews': reviews or []
            }
        except Exception as e:
            logger.error(f"Error retrieving pending reviews: {e}")
            raise
    
    def submit_review(self, review_id, reviewer_id, decision, notes):
        """Submit human review decision"""
        try:
            Database.update_review_status(review_id, decision, reviewer_id, notes)
            logger.info(f"Review {review_id} submitted by {reviewer_id}")
            return {
                'success': True,
                'review_id': review_id,
                'status': decision
            }
        except Exception as e:
            logger.error(f"Error submitting review: {e}")
            raise
