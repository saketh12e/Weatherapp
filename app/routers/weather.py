from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
import logging

from app.core.database import get_db
from app.services.weather_service import get_weather_service
from app.schemas.weather import (
    CurrentWeatherResponse,
    ForecastResponse,
    WeatherQueriesResponse,
    WeatherQueryResponse,
    WeatherQueryUpdate,
    ErrorResponse,
    SuccessResponse
)

# Configure logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/current", response_model=CurrentWeatherResponse)
async def get_current_weather(
    location: str = Query(..., description="City name, zip code, or coordinates (lat,lon)"),
    weather_service = Depends(get_weather_service)
):
    """Get current weather for a location.
    
    Args:
        location: City name (e.g., "London"), zip code (e.g., "10001" or "10001,US"), 
                 or coordinates (e.g., "40.7128,-74.0060")
    
    Returns:
        Current weather data including temperature, humidity, wind, etc.
    """
    try:
        if not location or not location.strip():
            raise HTTPException(status_code=400, detail="Location parameter is required")
        
        weather_data = await weather_service.get_current_weather(location.strip())
        return weather_data
        
    except ValueError as e:
        logger.error(f"Invalid request for current weather: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting current weather: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/forecast", response_model=ForecastResponse)
async def get_weather_forecast(
    location: str = Query(..., description="City name, zip code, or coordinates (lat,lon)"),
    weather_service = Depends(get_weather_service)
):
    """Get 5-day weather forecast for a location.
    
    Args:
        location: City name (e.g., "London"), zip code (e.g., "10001" or "10001,US"), 
                 or coordinates (e.g., "40.7128,-74.0060")
    
    Returns:
        5-day weather forecast with 3-hour intervals
    """
    try:
        if not location or not location.strip():
            raise HTTPException(status_code=400, detail="Location parameter is required")
        
        forecast_data = await weather_service.get_forecast(location.strip())
        return forecast_data
        
    except ValueError as e:
        logger.error(f"Invalid request for forecast: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting forecast: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/queries", response_model=WeatherQueriesResponse)
def get_weather_queries(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    db: Session = Depends(get_db),
    weather_service = Depends(get_weather_service)
):
    """Get paginated list of weather queries.
    
    Args:
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return (1-1000)
    
    Returns:
        Paginated list of weather queries with metadata
    """
    try:
        queries = weather_service.get_weather_queries(db, skip=skip, limit=limit)
        
        # Get total count for pagination
        from app.models.weather import WeatherQuery
        total = db.query(WeatherQuery).count()
        
        return {
            "queries": queries,
            "total": total,
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"Error getting weather queries: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/query/{query_id}", response_model=WeatherQueryResponse)
def get_weather_query(
    query_id: int,
    db: Session = Depends(get_db),
    weather_service = Depends(get_weather_service)
):
    """Get a specific weather query by ID.
    
    Args:
        query_id: ID of the weather query
    
    Returns:
        Weather query details
    """
    try:
        query = weather_service.get_weather_query_by_id(db, query_id)
        if not query:
            raise HTTPException(status_code=404, detail="Weather query not found")
        
        return query
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting weather query {query_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/query/{query_id}", response_model=WeatherQueryResponse)
def update_weather_query(
    query_id: int,
    query_update: WeatherQueryUpdate,
    db: Session = Depends(get_db),
    weather_service = Depends(get_weather_service)
):
    """Update a weather query.
    
    Args:
        query_id: ID of the weather query to update
        query_update: Updated query data
    
    Returns:
        Updated weather query
    """
    try:
        # Only update non-None fields
        update_data = {k: v for k, v in query_update.dict().items() if v is not None}
        
        if not update_data:
            raise HTTPException(status_code=400, detail="No valid fields to update")
        
        updated_query = weather_service.update_weather_query(db, query_id, **update_data)
        if not updated_query:
            raise HTTPException(status_code=404, detail="Weather query not found")
        
        return updated_query
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating weather query {query_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/query/{query_id}", response_model=SuccessResponse)
def delete_weather_query(
    query_id: int,
    db: Session = Depends(get_db),
    weather_service = Depends(get_weather_service)
):
    """Delete a weather query and its associated data.
    
    Args:
        query_id: ID of the weather query to delete
    
    Returns:
        Success confirmation
    """
    try:
        success = weather_service.delete_weather_query(db, query_id)
        if not success:
            raise HTTPException(status_code=404, detail="Weather query not found")
        
        return {"message": f"Weather query {query_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting weather query {query_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")