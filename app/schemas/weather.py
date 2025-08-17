from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class LocationResponse(BaseModel):
    """Schema for location information in responses."""
    city: str
    country: str
    coordinates: dict


class WeatherInfo(BaseModel):
    """Schema for weather information."""
    temperature: float
    feels_like: float
    humidity: int
    pressure: int
    visibility: Optional[int] = None
    description: str
    main: str
    icon: str


class WindInfo(BaseModel):
    """Schema for wind information."""
    speed: float
    direction: Optional[int] = None
    gust: Optional[float] = None


class CloudInfo(BaseModel):
    """Schema for cloud information."""
    cloudiness: int


class PrecipitationInfo(BaseModel):
    """Schema for precipitation information."""
    rain_1h: Optional[float] = None
    rain_3h: Optional[float] = None
    snow_1h: Optional[float] = None
    snow_3h: Optional[float] = None
    probability: Optional[float] = None


class TimestampInfo(BaseModel):
    """Schema for timestamp information."""
    observation_time: str
    sunrise: Optional[str] = None
    sunset: Optional[str] = None


class CurrentWeatherResponse(BaseModel):
    """Schema for current weather response."""
    query_id: int
    location: LocationResponse
    weather: WeatherInfo
    wind: WindInfo
    clouds: CloudInfo
    precipitation: PrecipitationInfo
    timestamps: TimestampInfo


class TemperatureInfo(BaseModel):
    """Schema for forecast temperature information."""
    current: float
    feels_like: float
    min: float
    max: float


class ForecastWeatherInfo(BaseModel):
    """Schema for forecast weather information."""
    main: str
    description: str
    icon: str


class ForecastItem(BaseModel):
    """Schema for individual forecast item."""
    datetime: str
    date: str
    temperature: TemperatureInfo
    weather: ForecastWeatherInfo
    humidity: int
    pressure: int
    wind: WindInfo
    clouds: CloudInfo
    precipitation: PrecipitationInfo


class ForecastResponse(BaseModel):
    """Schema for forecast response."""
    query_id: int
    location: LocationResponse
    forecast_count: int
    forecasts: List[ForecastItem]


class WeatherQueryResponse(BaseModel):
    """Schema for weather query response."""
    id: int
    location_input: str
    location_type: str
    query_type: str
    timestamp: datetime
    response_status: str
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class WeatherQueriesResponse(BaseModel):
    """Schema for paginated weather queries response."""
    queries: List[WeatherQueryResponse]
    total: int
    skip: int
    limit: int


class WeatherQueryUpdate(BaseModel):
    """Schema for updating weather query."""
    location_input: Optional[str] = None
    error_message: Optional[str] = None


class InfoResponse(BaseModel):
    """Schema for application info response."""
    app_name: str
    version: str
    developer_name: str
    company_description: str
    api_documentation: str


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str
    detail: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class SuccessResponse(BaseModel):
    """Schema for success responses."""
    message: str
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())