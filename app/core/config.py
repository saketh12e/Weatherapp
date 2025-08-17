from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenWeatherMap API Configuration
    openweather_api_key: str
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5"
    
    # Database Configuration
    database_url: str = "sqlite:///./data/weather.db"
    
    # Application Configuration
    app_name: str = "Weather API Service"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Developer Information
    developer_name: str = "Your Name"
    company_description: str = "Weather application backend service providing real-time weather data and forecasts"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Request Configuration
    request_timeout: int = 30
    max_retries: int = 3
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Create settings instance
settings = Settings()


def ensure_data_directory():
    """Ensure the data directory exists for the SQLite database."""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    return data_dir


def get_database_url() -> str:
    """Get the database URL and ensure the data directory exists."""
    ensure_data_directory()
    return settings.database_url


def get_openweather_config() -> dict:
    """Get OpenWeatherMap API configuration."""
    return {
        "api_key": settings.openweather_api_key,
        "base_url": settings.openweather_base_url,
        "timeout": settings.request_timeout,
        "max_retries": settings.max_retries
    }


def get_app_info() -> dict:
    """Get application information for the info endpoint."""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "developer_name": settings.developer_name,
        "company_description": settings.company_description,
        "api_documentation": "/docs"
    }