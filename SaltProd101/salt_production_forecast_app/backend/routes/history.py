"""
History Routes - API endpoints for prediction history
GET /history - Get past predictions
GET /history/{region_id} - Get predictions for specific region
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db
from services.database_service import get_db_service
from models.schemas import HistoryResponse, PredictionHistory
from config import REGIONS

router = APIRouter(prefix="/history", tags=["History"])


@router.get("", response_model=HistoryResponse)
def get_all_predictions(limit: int = 100, db: Session = Depends(get_db)):
    """
    Get all predictions from database
    
    Args:
        limit: Maximum number of predictions to return (default: 100)
        
    Returns:
        List of all predictions
    """
    try:
        db_service = get_db_service()
        predictions = db_service.get_all_predictions(db, limit=limit)
        
        prediction_list = [
            {
                "id": p.id,
                "region_name": REGIONS.get(p.region_id, {}).get("name", f"Unknown Region {p.region_id}"),
                "prediction": p.prediction_label,
                "prediction_label": "INCREASE" if p.prediction_label == 1 else "DECREASE",
                "probability": p.prediction_probability,
                "confidence": p.confidence_level,
                "prediction_date": p.prediction_date,
                "reasoning": p.reasoning
            }
            for p in predictions
        ]
        
        return {
            "region_id": None,
            "total_predictions": len(prediction_list),
            "predictions": prediction_list
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve prediction history: {str(e)}"
        )


@router.get("/{region_id}", response_model=HistoryResponse)
def get_region_predictions(region_id: int, limit: int = 20, db: Session = Depends(get_db)):
    """
    Get prediction history for a specific region
    
    Args:
        region_id: Region ID (1-6)
        limit: Maximum number of predictions to return (default: 20)
        
    Returns:
        List of predictions for the region
    """
    # Validate region ID
    if region_id not in REGIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid region_id. Must be 1-6"
        )
    
    try:
        db_service = get_db_service()
        predictions = db_service.get_predictions_by_region(db, region_id, limit=limit)
        
        prediction_list = [
            {
                "id": p.id,
                "region_name": REGIONS[p.region_id]["name"],
                "prediction": p.prediction_label,
                "prediction_label": "INCREASE" if p.prediction_label == 1 else "DECREASE",
                "probability": p.prediction_probability,
                "confidence": p.confidence_level,
                "prediction_date": p.prediction_date,
                "reasoning": p.reasoning
            }
            for p in predictions
        ]
        
        return {
            "region_id": region_id,
            "total_predictions": len(prediction_list),
            "predictions": prediction_list
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve prediction history: {str(e)}"
        )