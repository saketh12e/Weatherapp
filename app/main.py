from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.database import create_tables, test_connection
from app.routers import weather, info

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting up FastAPI Weather Application...")
    
    try:
        # Test database connection
        if test_connection():
            logger.info("Database connection successful")
        else:
            logger.warning("Database connection test failed")
        
        # Create tables
        create_tables()
        logger.info("Database tables created/verified")
        
        # Validate OpenWeatherMap API configuration
        from app.services.openweather_client import OpenWeatherMapClient
        client = OpenWeatherMapClient()
        try:
            # Note: API key validation will be done on first API call
            logger.info("OpenWeatherMap client initialized - API key will be validated on first request")
        except Exception as e:
            logger.warning(f"OpenWeatherMap client initialization warning: {e}")
            
    except Exception as e:
        logger.error(f"Startup error: {e}")
        # Don't raise here to allow app to start even with some issues
    
    yield
    
    # Shutdown
    logger.info("Shutting down FastAPI Weather Application...")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A comprehensive weather API service providing current weather data and forecasts using OpenWeatherMap API",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(weather.router)
app.include_router(info.router)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def read_root():
    """Root endpoint with basic API information."""
    return {
        "message": f"Welcome to {settings.app_name} v{settings.app_version}",
        "documentation": "/docs",
        "developer": settings.developer_name,
        "endpoints": {
            "current_weather": "/weather/current?location={location}",
            "forecast": "/weather/forecast?location={location}",
            "queries": "/weather/queries",
            "info": "/info"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": settings.app_name}


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}")
    return HTTPException(
        status_code=500,
        detail="An unexpected error occurred. Please try again later."
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )