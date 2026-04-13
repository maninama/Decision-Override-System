"""
Pydantic Models
Request and response validation for API endpoints
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any


class TransactionRequest(BaseModel):
    """Transaction request model"""
    user_id: str = Field(..., min_length=1, max_length=50, description="User account identifier")
    transaction_amount: float = Field(..., gt=0, description="Transaction value in rupees")
    frequency_last_24h: int = Field(..., ge=0, description="Number of transactions in 24 hours")
    historical_success_rate: float = Field(..., ge=0, le=1, description="Historical approval rate (0-1)")
    anomaly_score: float = Field(..., ge=0, le=1, description="Anomaly detection score (0-1)")
    transaction_id: Optional[str] = Field(None, max_length=50, description="Optional transaction ID")
    
    @validator('transaction_amount')
    def validate_amount(cls, v):
        if v < 0:
            raise ValueError('Transaction amount must be positive')
        if v > 10000000:
            raise ValueError('Transaction amount exceeds maximum limit')
        return round(v, 2)
    
    class Config:
        schema_extra = {
            "example": {
                "user_id": "USER123456",
                "transaction_amount": 52000,
                "frequency_last_24h": 15,
                "historical_success_rate": 0.78,
                "anomaly_score": 0.42
            }
        }


class DecisionResponse(BaseModel):
    """Decision response model"""
    decision_id: str = Field(..., description="Unique decision identifier")
    transaction_id: str = Field(..., description="Transaction identifier")
    final_decision: str = Field(..., description="AUTO_APPROVE, MANUAL_REVIEW, or AUTO_REJECT")
    ml_prediction: str = Field(..., description="ML model prediction (ALLOW or REJECT)")
    ml_confidence: float = Field(..., ge=0, le=1, description="ML confidence probability")
    confidence_zone: str = Field(..., description="HIGH_CONFIDENCE, MEDIUM_CONFIDENCE, or LOW_CONFIDENCE")
    risk_level: str = Field(..., description="LOW, MEDIUM, or HIGH")
    individual_risks: Dict[str, str] = Field(..., description="Risk assessment across dimensions")
    override_reason: List[str] = Field(..., description="Explanation for decision")
    decision_path: str = Field(..., description="Decision flow path")
    timestamp: str = Field(..., description="Decision timestamp in ISO format")
    
    class Config:
        schema_extra = {
            "example": {
                "decision_id": "DEC-2026-00192",
                "transaction_id": "TXN-ABC123DEF456",
                "final_decision": "MANUAL_REVIEW",
                "ml_prediction": "ALLOW",
                "ml_confidence": 0.61,
                "confidence_zone": "MEDIUM_CONFIDENCE",
                "risk_level": "MEDIUM",
                "individual_risks": {
                    "amount_risk": "MEDIUM",
                    "anomaly_risk": "HIGH",
                    "reliability_risk": "LOW"
                },
                "override_reason": [
                    "Medium confidence score (0.61) requires additional validation",
                    "High transaction value (₹52,000) exceeds auto-approval threshold",
                    "Unusual activity spike detected (15 transactions in 24 hours)"
                ],
                "decision_path": "ML_PREDICTION → CONFIDENCE_CLASSIFICATION → RISK_ANALYSIS → OVERRIDE_LOGIC → FINAL_DECISION",
                "timestamp": "2026-01-30T17:27:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Error response model"""
    error: bool = Field(True, description="Error flag")
    error_code: str = Field(..., description="Error code identifier")
    message: str = Field(..., description="Error message description")
    timestamp: str = Field(..., description="Error timestamp")
    
    class Config:
        schema_extra = {
            "example": {
                "error": True,
                "error_code": "INVALID_INPUT",
                "message": "Transaction amount must be a positive number",
                "timestamp": "2026-01-30T17:27:00Z"
            }
        }


class ReviewRequest(BaseModel):
    """Human review submission model"""
    review_id: str = Field(..., description="Review identifier")
    reviewer_id: str = Field(..., description="Reviewer identifier")
    decision: str = Field(..., description="APPROVED or REJECTED")
    notes: str = Field(..., description="Reviewer notes and comments")
    
    @validator('decision')
    def validate_decision(cls, v):
        if v not in ['APPROVED', 'REJECTED']:
            raise ValueError('Decision must be APPROVED or REJECTED')
        return v


class ReviewResponse(BaseModel):
    """Review submission response"""
    success: bool = Field(..., description="Success status")
    review_id: str = Field(..., description="Review identifier")
    status: str = Field(..., description="Review status")
    timestamp: str = Field(..., description="Submission timestamp")


class DecisionStatusResponse(BaseModel):
    """Decision status response"""
    found: bool = Field(..., description="Whether decision was found")
    decision: Optional[Dict[str, Any]] = Field(None, description="Decision details if found")
    message: Optional[str] = Field(None, description="Message if not found")


class PendingReviewsResponse(BaseModel):
    """Pending reviews response"""
    count: int = Field(..., description="Number of pending reviews")
    reviews: List[Dict[str, Any]] = Field(..., description="List of pending reviews")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="System status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="API version")
    environment: str = Field(..., description="Environment (development/production)")
