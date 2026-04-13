"""
API Routes
FastAPI endpoint handlers for decision evaluation and management
"""
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from api.schemas import (
    TransactionRequest, DecisionResponse, ErrorResponse, ReviewRequest,
    ReviewResponse, DecisionStatusResponse, PendingReviewsResponse, HealthResponse
)
from services.decision_processor import DecisionProcessor
from config.settings import config

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["decision"])
decision_processor = DecisionProcessor()


@router.post(
    "/decision/evaluate",
    response_model=DecisionResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Evaluate Transaction Decision",
    description="Process a transaction through the ML Decision Override System"
)
async def evaluate_decision(transaction: TransactionRequest):
    """
    Evaluate transaction decision
    
    Endpoint that accepts transaction data and returns a decision after:
    1. ML Prediction
    2. Confidence Classification
    3. Risk Analysis
    4. Override Logic
    5. Explanation Generation
    """
    try:
        logger.info(f"Received decision request for user {transaction.user_id}")
        
        # Convert Pydantic model to dict
        transaction_data = transaction.dict()
        
        # Process through decision pipeline
        decision_result = decision_processor.process_transaction(transaction_data)
        
        return decision_result
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error evaluating decision: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while processing decision"
        )


@router.get(
    "/decision/{decision_id}",
    response_model=DecisionStatusResponse,
    summary="Get Decision Status",
    description="Retrieve status and details of a specific decision"
)
async def get_decision_status(decision_id: str):
    """Get decision status by ID"""
    try:
        logger.info(f"Retrieving decision {decision_id}")
        
        result = decision_processor.get_decision_status(decision_id)
        
        if not result['found']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Decision {decision_id} not found"
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving decision: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving decision"
        )


@router.get(
    "/reviews/pending",
    response_model=PendingReviewsResponse,
    summary="Get Pending Reviews",
    description="Retrieve all pending human reviews"
)
async def get_pending_reviews():
    """Get all pending human reviews"""
    try:
        logger.info("Retrieving pending reviews")
        
        result = decision_processor.get_pending_reviews()
        
        return result
        
    except Exception as e:
        logger.error(f"Error retrieving pending reviews: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving pending reviews"
        )


@router.post(
    "/review/submit",
    response_model=ReviewResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Submit Human Review",
    description="Submit human review decision for a decision marked for manual review"
)
async def submit_review(review: ReviewRequest):
    """Submit human review decision"""
    try:
        logger.info(f"Submitting review {review.review_id}")
        
        result = decision_processor.submit_review(
            review.review_id,
            review.reviewer_id,
            review.decision,
            review.notes
        )
        
        return ReviewResponse(
            success=result['success'],
            review_id=result['review_id'],
            status=result['status'],
            timestamp=datetime.utcnow().isoformat() + 'Z'
        )
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error submitting review: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error submitting review"
        )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Check system health and availability"
)
async def health_check():
    """Health check endpoint"""
    try:
        return HealthResponse(
            status="healthy",
            service="ML Decision Override System",
            version="1.0.0",
            environment=config.ENVIRONMENT
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service unavailable"
        )


@router.get(
    "/info",
    summary="System Information",
    description="Get system configuration and thresholds"
)
async def system_info():
    """Get system information and configuration"""
    try:
        from services.confidence_classifier import ConfidenceZoneClassifier
        from services.risk_analyzer import RiskAnalysisEngine
        from services.decision_engine import DecisionOverrideEngine
        
        return {
            'service': 'ML Decision Override System',
            'version': '1.0.0',
            'environment': config.ENVIRONMENT,
            'confidence_thresholds': ConfidenceZoneClassifier.get_threshold_info(),
            'risk_thresholds': RiskAnalysisEngine.get_threshold_info(),
            'decision_matrix': DecisionOverrideEngine.get_decision_matrix()
        }
    except Exception as e:
        logger.error(f"Error retrieving system info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving system information"
        )
