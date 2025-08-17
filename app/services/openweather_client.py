import httpx
import asyncio
from typing import Dict, Any, Optional, Tuple
import logging
from datetime import datetime
from app.core.config import get_openweather_config

# Configure logging
logger = logging.getLogger(__name__)


class OpenWeatherMapClient:
    """Client for interacting with OpenWeatherMap API."""
    
    def __init__(self):
        self.config = get_openweather_config()
        self.api_key = self.config["api_key"]
        self.base_url = self.config["base_url"]
        self.timeout = self.config["timeout"]
        self.max_retries = self.config["max_retries"]
    
    def _parse_location_input(self, location: str) -> Tuple[str, str]:
        """Parse location input and determine the query type.
        
        Returns:
            Tuple of (query_string, location_type)
        """
        location = location.strip()
        
        # Check if it's coordinates (lat,lon)
        if ',' in location:
            try:
                parts = location.split(',')
                if len(parts) == 2:
                    lat = float(parts[0].strip())
                    lon = float(parts[1].strip())
                    if -90 <= lat <= 90 and -180 <= lon <= 180:
                        return f"lat={lat}&lon={lon}", "coordinates"
            except ValueError:
                pass
        
        # Check if it's a zip code (US format: 12345 or 12345,US)
        if location.replace(',', '').replace(' ', '').isdigit() or \
           (len(location.split(',')) == 2 and location.split(',')[0].strip().isdigit()):
            return f"zip={location}", "zip"
        
        # Default to city name
        return f"q={location}", "city"
    
    async def _make_request(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make HTTP request to OpenWeatherMap API with retry logic."""
        params["appid"] = self.api_key
        params["units"] = "metric"  # Use Celsius
        
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.get(url, params=params)
                    
                    if response.status_code == 200:
                        return response.json()
                    elif response.status_code == 401:
                        raise ValueError("Invalid API key")
                    elif response.status_code == 404:
                        raise ValueError("Location not found")
                    elif response.status_code == 429:
                        # Rate limit exceeded
                        if attempt < self.max_retries - 1:
                            wait_time = 2 ** attempt  # Exponential backoff
                            logger.warning(f"Rate limit exceeded, waiting {wait_time}s before retry")
                            await asyncio.sleep(wait_time)
                            continue
                        raise ValueError("API rate limit exceeded")
                    else:
                        response.raise_for_status()
                        
            except httpx.TimeoutException:
                if attempt < self.max_retries - 1:
                    logger.warning(f"Request timeout, attempt {attempt + 1}/{self.max_retries}")
                    await asyncio.sleep(1)
                    continue
                raise ValueError("Request timeout")
            except httpx.RequestError as e:
                if attempt < self.max_retries - 1:
                    logger.warning(f"Request error: {e}, attempt {attempt + 1}/{self.max_retries}")
                    await asyncio.sleep(1)
                    continue
                raise ValueError(f"Request failed: {str(e)}")
        
        raise ValueError("Max retries exceeded")
    
    async def get_current_weather(self, location: str) -> Dict[str, Any]:
        """Get current weather data for a location.
        
        Args:
            location: City name, zip code, or coordinates (lat,lon)
            
        Returns:
            Dictionary containing current weather data
        """
        try:
            query_string, location_type = self._parse_location_input(location)
            
            # Parse query string into params dict
            params = {}
            for param in query_string.split('&'):
                key, value = param.split('=')
                params[key] = value
            
            data = await self._make_request("weather", params)
            
            # Add metadata
            data["_metadata"] = {
                "location_input": location,
                "location_type": location_type,
                "query_type": "current",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching current weather for {location}: {e}")
            raise
    
    async def get_forecast(self, location: str) -> Dict[str, Any]:
        """Get 5-day weather forecast for a location.
        
        Args:
            location: City name, zip code, or coordinates (lat,lon)
            
        Returns:
            Dictionary containing 5-day forecast data
        """
        try:
            query_string, location_type = self._parse_location_input(location)
            
            # Parse query string into params dict
            params = {}
            for param in query_string.split('&'):
                key, value = param.split('=')
                params[key] = value
            
            data = await self._make_request("forecast", params)
            
            # Add metadata
            data["_metadata"] = {
                "location_input": location,
                "location_type": location_type,
                "query_type": "forecast",
                "timestamp": datetime.utcnow().isoformat()
            }
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching forecast for {location}: {e}")
            raise
    
    def validate_api_key(self) -> bool:
        """Validate the API key by making a simple request."""
        try:
            # Use asyncio.run for synchronous validation
            async def _validate():
                params = {"q": "London", "appid": self.api_key}
                async with httpx.AsyncClient(timeout=10) as client:
                    response = await client.get(f"{self.base_url}/weather", params=params)
                    return response.status_code != 401
            
            return asyncio.run(_validate())
        except Exception as e:
            logger.error(f"API key validation failed: {e}")
            return False


# Global client instance
_client_instance: Optional[OpenWeatherMapClient] = None


def get_openweather_client() -> OpenWeatherMapClient:
    """Get or create OpenWeatherMap client instance."""
    global _client_instance
    if _client_instance is None:
        _client_instance = OpenWeatherMapClient()
    return _client_instance