from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Optional

Base = declarative_base()


class WeatherQuery(Base):
    """Model for storing weather query history."""
    __tablename__ = "weather_queries"
    
    id = Column(Integer, primary_key=True, index=True)
    location_input = Column(String(255), nullable=False, index=True)
    location_type = Column(String(50), nullable=False)  # 'city', 'zip', 'coordinates'
    query_type = Column(String(50), nullable=False)  # 'current', 'forecast'
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    response_status = Column(String(20), nullable=False)  # 'success', 'error'
    error_message = Column(Text, nullable=True)
    
    # Relationships
    weather_data = relationship("WeatherData", back_populates="query", cascade="all, delete-orphan")
    forecast_data = relationship("ForecastData", back_populates="query", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_location_timestamp', 'location_input', 'timestamp'),
        Index('idx_query_type_timestamp', 'query_type', 'timestamp'),
    )


class WeatherData(Base):
    """Model for storing current weather data."""
    __tablename__ = "weather_data"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("weather_queries.id"), nullable=False, index=True)
    
    # Location information
    city_name = Column(String(255), nullable=False)
    country_code = Column(String(10), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Weather information
    temperature = Column(Float, nullable=False)  # Celsius
    feels_like = Column(Float, nullable=False)  # Celsius
    humidity = Column(Integer, nullable=False)  # Percentage
    pressure = Column(Integer, nullable=False)  # hPa
    visibility = Column(Integer, nullable=True)  # meters
    uv_index = Column(Float, nullable=True)
    
    # Weather conditions
    weather_main = Column(String(100), nullable=False)  # e.g., "Rain", "Clear"
    weather_description = Column(String(255), nullable=False)  # e.g., "light rain"
    weather_icon = Column(String(10), nullable=False)  # OpenWeather icon code
    
    # Wind information
    wind_speed = Column(Float, nullable=False)  # m/s
    wind_direction = Column(Integer, nullable=True)  # degrees
    wind_gust = Column(Float, nullable=True)  # m/s
    
    # Cloud and precipitation
    cloudiness = Column(Integer, nullable=False)  # percentage
    rain_1h = Column(Float, nullable=True)  # mm
    rain_3h = Column(Float, nullable=True)  # mm
    snow_1h = Column(Float, nullable=True)  # mm
    snow_3h = Column(Float, nullable=True)  # mm
    
    # Timestamps
    observation_time = Column(DateTime, nullable=False)
    sunrise = Column(DateTime, nullable=True)
    sunset = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship
    query = relationship("WeatherQuery", back_populates="weather_data")
    
    # Indexes
    __table_args__ = (
        Index('idx_location_coords', 'latitude', 'longitude'),
        Index('idx_city_country', 'city_name', 'country_code'),
        Index('idx_observation_time', 'observation_time'),
    )


class ForecastData(Base):
    """Model for storing weather forecast data."""
    __tablename__ = "forecast_data"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("weather_queries.id"), nullable=False, index=True)
    
    # Forecast timing
    forecast_time = Column(DateTime, nullable=False, index=True)
    forecast_date = Column(String(10), nullable=False)  # YYYY-MM-DD format
    
    # Location information (same as weather_data)
    city_name = Column(String(255), nullable=False)
    country_code = Column(String(10), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Weather information
    temperature = Column(Float, nullable=False)  # Celsius
    feels_like = Column(Float, nullable=False)  # Celsius
    temp_min = Column(Float, nullable=False)  # Celsius
    temp_max = Column(Float, nullable=False)  # Celsius
    humidity = Column(Integer, nullable=False)  # Percentage
    pressure = Column(Integer, nullable=False)  # hPa
    
    # Weather conditions
    weather_main = Column(String(100), nullable=False)
    weather_description = Column(String(255), nullable=False)
    weather_icon = Column(String(10), nullable=False)
    
    # Wind information
    wind_speed = Column(Float, nullable=False)  # m/s
    wind_direction = Column(Integer, nullable=True)  # degrees
    wind_gust = Column(Float, nullable=True)  # m/s
    
    # Cloud and precipitation
    cloudiness = Column(Integer, nullable=False)  # percentage
    rain_3h = Column(Float, nullable=True)  # mm
    snow_3h = Column(Float, nullable=True)  # mm
    
    # Probability of precipitation
    pop = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationship
    query = relationship("WeatherQuery", back_populates="forecast_data")
    
    # Indexes
    __table_args__ = (
        Index('idx_forecast_time_location', 'forecast_time', 'city_name'),
        Index('idx_forecast_date', 'forecast_date'),
        Index('idx_location_coords_forecast', 'latitude', 'longitude'),
    )