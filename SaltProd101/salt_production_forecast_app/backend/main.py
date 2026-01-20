"""
Salt Production Forecast - FastAPI Backend
Main application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.database import create_all_tables, SessionLocal
from services.database_service import get_db_service
from routes import regions, weather, predictions, history
from config import DEBUG, HOST, PORT, REGIONS
import uvicorn

# Create FastAPI app
app = FastAPI(
    title="Salt Production Forecast API",
    description="API for predicting salt production increases/decreases in Gujarat regions based on weather forecasts",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (can be restricted in production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(regions.router)
app.include_router(weather.router)
app.include_router(predictions.router)
app.include_router(history.router)


@app.on_event("startup")
def startup_event():
    """Initialize database and regions on startup"""
    # Create all tables
    create_all_tables()
    
    # Initialize regions
    db = SessionLocal()
    try:
        db_service = get_db_service()
        db_service.initialize_regions(db)
    finally:
        db.close()


@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "name": "Salt Production Forecast API",
        "version": "1.0.0",
        "description": "Predicts salt production changes in Gujarat regions",
        "regions": list(REGIONS.values()),
        "endpoints": {
            "get_regions": "GET /regions",
            "get_weather": "GET /weather/{region_id}",
            "make_prediction": "POST /predict",
            "get_all_history": "GET /history",
            "get_region_history": "GET /history/{region_id}",
            "api_docs": "GET /docs",
            "api_redoc": "GET /redoc"
        }
    }


@app.get("/health")
def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Salt Production Forecast API"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=DEBUG
    )