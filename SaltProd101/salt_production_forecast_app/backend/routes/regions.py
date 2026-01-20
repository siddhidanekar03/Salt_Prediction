"""
Regions Routes - API endpoints for salt production regions
GET /regions - Get all 6 Gujarat salt production regions
GET /regions/{region_id} - Get specific region details
"""

from fastapi import APIRouter, HTTPException
from models.schemas import RegionsResponse, RegionResponse
from config import REGIONS

router = APIRouter(prefix="/regions", tags=["Regions"])


@router.get("", response_model=RegionsResponse)
def get_all_regions():
    """
    Get all 6 Gujarat salt production regions
    
    Returns:
        List of all regions with coordinates and descriptions
    """
    return {
        "regions": list(REGIONS.values())
    }


@router.get("/{region_id}", response_model=RegionResponse)
def get_region(region_id: int):
    """
    Get specific region details
    
    Args:
        region_id: Region ID (1-6)
        
    Returns:
        Region details including coordinates and description
    """
    if region_id not in REGIONS:
        raise HTTPException(
            status_code=404,
            detail=f"Region {region_id} not found. Valid region IDs are 1-6."
        )
    
    return REGIONS[region_id]
