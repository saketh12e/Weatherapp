from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
import logging

from app.models.weather import WeatherQuery, WeatherData, ForecastData
from app.services.openweather_client import get_openweather_client
from app.core.database import get_db_session

# Configure logging
logger = logging.getLogger(__name__)


class WeatherService:
    """Service layer for weather operations."""
    
    def __init__(self):
        self.openweather_client = get_openweather_client()
    
    def _parse_datetime(self, timestamp: int) -> datetime:
        """Parse Unix timestamp to datetime object."""
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)
    
    def _save_weather_query(self, db: Session, location_input: str, location_type: str, 
                           query_type: str, status: str, error_message: Optional[str] = None) -> WeatherQuery:
        """Save weather query to database."""
        query = WeatherQuery(
            location_input=location_input,
            location_type=location_type,
            query_type=query_type,
            response_status=status,
            error_message=error_message
        )
        db.add(query)
        db.commit()
        db.refresh(query)
        return query
    
    def _save_current_weather_data(self, db: Session, query_id: int, weather_data: Dict[str, Any]) -> WeatherData:
        """Save current weather data to database."""
        # Extract data from OpenWeatherMap response
        coord = weather_data.get("coord", {})
        main = weather_data.get("main", {})
        weather = weather_data.get("weather", [{}])[0]
        wind = weather_data.get("wind", {})
        clouds = weather_data.get("clouds", {})
        rain = weather_data.get("rain", {})
        snow = weather_data.get("snow", {})
        sys_data = weather_data.get("sys", {})
        
        weather_record = WeatherData(
            query_id=query_id,
            city_name=weather_data.get("name", ""),
            country_code=sys_data.get("country", ""),
            latitude=coord.get("lat", 0.0),
            longitude=coord.get("lon", 0.0),
            temperature=main.get("temp", 0.0),
            feels_like=main.get("feels_like", 0.0),
            humidity=main.get("humidity", 0),
            pressure=main.get("pressure", 0),
            visibility=weather_data.get("visibility"),
            uv_index=None,  # Not available in current weather API
            weather_main=weather.get("main", ""),
            weather_description=weather.get("description", ""),
            weather_icon=weather.get("icon", ""),
            wind_speed=wind.get("speed", 0.0),
            wind_direction=wind.get("deg"),
            wind_gust=wind.get("gust"),
            cloudiness=clouds.get("all", 0),
            rain_1h=rain.get("1h"),
            rain_3h=rain.get("3h"),
            snow_1h=snow.get("1h"),
            snow_3h=snow.get("3h"),
            observation_time=self._parse_datetime(weather_data.get("dt", 0)),
            sunrise=self._parse_datetime(sys_data.get("sunrise", 0)) if sys_data.get("sunrise") else None,
            sunset=self._parse_datetime(sys_data.get("sunset", 0)) if sys_data.get("sunset") else None
        )
        
        db.add(weather_record)
        db.commit()
        db.refresh(weather_record)
        return weather_record
    
    def _save_forecast_data(self, db: Session, query_id: int, forecast_data: Dict[str, Any]) -> List[ForecastData]:
        """Save forecast data to database."""
        city = forecast_data.get("city", {})
        coord = city.get("coord", {})
        
        forecast_records = []
        
        for item in forecast_data.get("list", []):
            main = item.get("main", {})
            weather = item.get("weather", [{}])[0]
            wind = item.get("wind", {})
            clouds = item.get("clouds", {})
            rain = item.get("rain", {})
            snow = item.get("snow", {})
            
            forecast_time = self._parse_datetime(item.get("dt", 0))
            
            forecast_record = ForecastData(
                query_id=query_id,
                forecast_time=forecast_time,
                forecast_date=forecast_time.strftime("%Y-%m-%d"),
                city_name=city.get("name", ""),
                country_code=city.get("country", ""),
                latitude=coord.get("lat", 0.0),
                longitude=coord.get("lon", 0.0),
                temperature=main.get("temp", 0.0),
                feels_like=main.get("feels_like", 0.0),
                temp_min=main.get("temp_min", 0.0),
                temp_max=main.get("temp_max", 0.0),
                humidity=main.get("humidity", 0),
                pressure=main.get("pressure", 0),
                weather_main=weather.get("main", ""),
                weather_description=weather.get("description", ""),
                weather_icon=weather.get("icon", ""),
                wind_speed=wind.get("speed", 0.0),
                wind_direction=wind.get("deg"),
                wind_gust=wind.get("gust"),
                cloudiness=clouds.get("all", 0),
                rain_3h=rain.get("3h"),
                snow_3h=snow.get("3h"),
                pop=item.get("pop")  # Probability of precipitation
            )
            
            db.add(forecast_record)
            forecast_records.append(forecast_record)
        
        db.commit()
        return forecast_records
    
    async def get_current_weather(self, location: str) -> Dict[str, Any]:
        """Get current weather for a location."""
        db = get_db_session()
        try:
            # Get weather data from API
            weather_data = await self.openweather_client.get_current_weather(location)
            metadata = weather_data.pop("_metadata", {})
            
            # Save query to database
            query = self._save_weather_query(
                db, 
                metadata.get("location_input", location),
                metadata.get("location_type", "unknown"),
                "current",
                "success"
            )
            
            # Save weather data
            weather_record = self._save_current_weather_data(db, query.id, weather_data)
            
            # Return formatted response
            return {
                "query_id": query.id,
                "location": {
                    "city": weather_record.city_name,
                    "country": weather_record.country_code,
                    "coordinates": {
                        "latitude": weather_record.latitude,
                        "longitude": weather_record.longitude
                    }
                },
                "weather": {
                    "temperature": weather_record.temperature,
                    "feels_like": weather_record.feels_like,
                    "humidity": weather_record.humidity,
                    "pressure": weather_record.pressure,
                    "visibility": weather_record.visibility,
                    "description": weather_record.weather_description,
                    "main": weather_record.weather_main,
                    "icon": weather_record.weather_icon
                },
                "wind": {
                    "speed": weather_record.wind_speed,
                    "direction": weather_record.wind_direction,
                    "gust": weather_record.wind_gust
                },
                "clouds": {
                    "cloudiness": weather_record.cloudiness
                },
                "precipitation": {
                    "rain_1h": weather_record.rain_1h,
                    "rain_3h": weather_record.rain_3h,
                    "snow_1h": weather_record.snow_1h,
                    "snow_3h": weather_record.snow_3h
                },
                "timestamps": {
                    "observation_time": weather_record.observation_time.isoformat(),
                    "sunrise": weather_record.sunrise.isoformat() if weather_record.sunrise else None,
                    "sunset": weather_record.sunset.isoformat() if weather_record.sunset else None
                }
            }
            
        except Exception as e:
            # Save failed query
            self._save_weather_query(
                db,
                location,
                "unknown",
                "current",
                "error",
                str(e)
            )
            logger.error(f"Error getting current weather: {e}")
            raise
        finally:
            db.close()
    
    async def get_forecast(self, location: str) -> Dict[str, Any]:
        """Get 5-day weather forecast for a location."""
        db = get_db_session()
        try:
            # Get forecast data from API
            forecast_data = await self.openweather_client.get_forecast(location)
            metadata = forecast_data.pop("_metadata", {})
            
            # Save query to database
            query = self._save_weather_query(
                db,
                metadata.get("location_input", location),
                metadata.get("location_type", "unknown"),
                "forecast",
                "success"
            )
            
            # Save forecast data
            forecast_records = self._save_forecast_data(db, query.id, forecast_data)
            
            # Format response
            city = forecast_data.get("city", {})
            coord = city.get("coord", {})
            
            forecasts = []
            for record in forecast_records:
                forecasts.append({
                    "datetime": record.forecast_time.isoformat(),
                    "date": record.forecast_date,
                    "temperature": {
                        "current": record.temperature,
                        "feels_like": record.feels_like,
                        "min": record.temp_min,
                        "max": record.temp_max
                    },
                    "weather": {
                        "main": record.weather_main,
                        "description": record.weather_description,
                        "icon": record.weather_icon
                    },
                    "humidity": record.humidity,
                    "pressure": record.pressure,
                    "wind": {
                        "speed": record.wind_speed,
                        "direction": record.wind_direction,
                        "gust": record.wind_gust
                    },
                    "clouds": {
                        "cloudiness": record.cloudiness
                    },
                    "precipitation": {
                        "rain_3h": record.rain_3h,
                        "snow_3h": record.snow_3h,
                        "probability": record.pop
                    }
                })
            
            return {
                "query_id": query.id,
                "location": {
                    "city": city.get("name", ""),
                    "country": city.get("country", ""),
                    "coordinates": {
                        "latitude": coord.get("lat", 0.0),
                        "longitude": coord.get("lon", 0.0)
                    }
                },
                "forecast_count": len(forecasts),
                "forecasts": forecasts
            }
            
        except Exception as e:
            # Save failed query
            self._save_weather_query(
                db,
                location,
                "unknown",
                "forecast",
                "error",
                str(e)
            )
            logger.error(f"Error getting forecast: {e}")
            raise
        finally:
            db.close()
    
    def get_weather_queries(self, db: Session, skip: int = 0, limit: int = 100) -> List[WeatherQuery]:
        """Get weather queries with pagination."""
        return db.query(WeatherQuery).order_by(desc(WeatherQuery.timestamp)).offset(skip).limit(limit).all()
    
    def get_weather_query_by_id(self, db: Session, query_id: int) -> Optional[WeatherQuery]:
        """Get a specific weather query by ID."""
        return db.query(WeatherQuery).filter(WeatherQuery.id == query_id).first()
    
    def delete_weather_query(self, db: Session, query_id: int) -> bool:
        """Delete a weather query and its associated data."""
        query = db.query(WeatherQuery).filter(WeatherQuery.id == query_id).first()
        if query:
            db.delete(query)
            db.commit()
            return True
        return False
    
    def update_weather_query(self, db: Session, query_id: int, **kwargs) -> Optional[WeatherQuery]:
        """Update a weather query."""
        query = db.query(WeatherQuery).filter(WeatherQuery.id == query_id).first()
        if query:
            for key, value in kwargs.items():
                if hasattr(query, key):
                    setattr(query, key, value)
            db.commit()
            db.refresh(query)
            return query
        return None


# Global service instance
_service_instance: Optional[WeatherService] = None


def get_weather_service() -> WeatherService:
    """Get or create weather service instance."""
    global _service_instance
    if _service_instance is None:
        _service_instance = WeatherService()
    return _service_instance