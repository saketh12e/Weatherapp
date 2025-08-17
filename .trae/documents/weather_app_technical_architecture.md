# Weather Application - Technical Architecture Document

## 1. Architecture Design

```mermaid
graph TD
    A[Client Applications] --> B[FastAPI Backend Service]
    B --> C[OpenWeatherMap API]
    B --> D[SQLite Database]
    B --> E[SQLAlchemy ORM]
    E --> D
    
    subgraph "Backend Layer"
        B
        E
    end
    
    subgraph "Data Layer"
        D
    end
    
    subgraph "External Services"
        C
    end
```

## 2. Technology Description

- **Backend**: FastAPI@0.104.1 + SQLAlchemy@2.0.23 + Pydantic@2.5.0
- **Database**: SQLite (file-based for development and production)
- **HTTP Client**: httpx@0.25.2 for OpenWeatherMap API calls
- **Environment Management**: python-dotenv@1.0.0
- **Development Tools**: uvicorn@0.24.0

## 3. Route Definitions

| Route | Purpose |
|-------|----------|
| GET /weather/current | Retrieve current weather data for a specified location |
| GET /weather/forecast | Get 5-day weather forecast for a location |
| POST /weather/query | Create a new weather query and store results |
| GET /weather/queries | List all stored weather queries with pagination |
| GET /weather/queries/{id} | Retrieve specific weather query by ID |
| PUT /weather/queries/{id} | Update an existing weather query |
| DELETE /weather/queries/{id} | Delete a weather query from database |
| GET /info | Display developer information and company details |
| GET /docs | Interactive API documentation (Swagger UI) |
| GET /health | Health check endpoint for service monitoring |

## 4. API Definitions

### 4.1 Core API

**Weather Query Creation**
```
POST /weather/query
```

Request:
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| location | string | true | City name, zip code, or "lat,lon" coordinates |
| units | string | false | Temperature units (metric, imperial, kelvin) |
| include_forecast | boolean | false | Whether to include 5-day forecast data |

Response:
| Param Name | Param Type | Description |
|------------|------------|-------------|
| id | integer | Unique query identifier |
| location | object | Processed location information |
| current_weather | object | Current weather conditions |
| forecast | array | 5-day forecast data (if requested) |
| created_at | string | Query timestamp |

Example Request:
```json
{
  "location": "New York, NY",
  "units": "metric",
  "include_forecast": true
}
```

Example Response:
```json
{
  "id": 1,
  "location": {
    "name": "New York",
    "country": "US",
    "lat": 40.7128,
    "lon": -74.0060
  },
  "current_weather": {
    "temperature": 22.5,
    "feels_like": 24.1,
    "humidity": 65,
    "pressure": 1013,
    "description": "partly cloudy",
    "wind_speed": 3.2
  },
  "forecast": [...],
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Query Retrieval**
```
GET /weather/queries
```

Query Parameters:
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| page | integer | false | Page number for pagination (default: 1) |
| limit | integer | false | Items per page (default: 10, max: 100) |
| location | string | false | Filter by location name |
| date_from | string | false | Filter queries from date (ISO format) |
| date_to | string | false | Filter queries to date (ISO format) |

Response:
| Param Name | Param Type | Description |
|------------|------------|-------------|
| queries | array | List of weather query objects |
| total | integer | Total number of queries |
| page | integer | Current page number |
| pages | integer | Total number of pages |

**Developer Information**
```
GET /info
```

Response:
| Param Name | Param Type | Description |
|------------|------------|-------------|
| developer_name | string | Developer's name |
| company_description | string | Brief company description |
| application_version | string | Current application version |
| api_documentation | string | Link to API documentation |

## 5. Server Architecture Diagram

```mermaid
graph TD
    A[FastAPI Application] --> B[Router Layer]
    B --> C[Service Layer]
    C --> D[Repository Layer]
    D --> E[SQLAlchemy ORM]
    E --> F[(SQLite Database)]
    
    C --> G[External API Client]
    G --> H[OpenWeatherMap API]
    
    subgraph "Application Layers"
        B
        C
        D
    end
    
    subgraph "Data Access"
        E
        F
    end
    
    subgraph "External Integration"
        G
        H
    end
```

## 6. Data Model

### 6.1 Data Model Definition

```mermaid
erDiagram
    WEATHER_QUERY ||--o{ WEATHER_DATA : contains
    WEATHER_QUERY ||--o{ FORECAST_DATA : includes
    LOCATION ||--|| WEATHER_QUERY : references
    
    WEATHER_QUERY {
        int id PK
        string location_input
        float latitude
        float longitude
        string location_name
        string country_code
        datetime created_at
        datetime updated_at
        string units
        boolean include_forecast
    }
    
    WEATHER_DATA {
        int id PK
        int query_id FK
        float temperature
        float feels_like
        int humidity
        int pressure
        string description
        string main_weather
        float wind_speed
        int wind_direction
        int visibility
        datetime observation_time
    }
    
    FORECAST_DATA {
        int id PK
        int query_id FK
        datetime forecast_time
        float temperature
        float temp_min
        float temp_max
        int humidity
        string description
        float wind_speed
        float precipitation_probability
    }
```

### 6.2 Data Definition Language

**Weather Query Table**
```sql
-- Create weather_queries table
CREATE TABLE weather_queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    location_input VARCHAR(255) NOT NULL,
    latitude REAL,
    longitude REAL,
    location_name VARCHAR(100),
    country_code VARCHAR(2),
    units VARCHAR(10) DEFAULT 'metric',
    include_forecast BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_weather_queries_location ON weather_queries(location_name);
CREATE INDEX idx_weather_queries_created_at ON weather_queries(created_at DESC);
CREATE INDEX idx_weather_queries_coordinates ON weather_queries(latitude, longitude);
```

**Weather Data Table**
```sql
-- Create weather_data table
CREATE TABLE weather_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_id INTEGER NOT NULL,
    temperature REAL NOT NULL,
    feels_like REAL,
    humidity INTEGER,
    pressure INTEGER,
    description VARCHAR(100),
    main_weather VARCHAR(50),
    wind_speed REAL,
    wind_direction INTEGER,
    visibility INTEGER,
    observation_time TIMESTAMP,
    FOREIGN KEY (query_id) REFERENCES weather_queries(id) ON DELETE CASCADE
);

-- Create indexes
CREATE INDEX idx_weather_data_query_id ON weather_data(query_id);
CREATE INDEX idx_weather_data_observation_time ON weather_data(observation_time DESC);
```

**Forecast Data Table**
```sql
-- Create forecast_data table
CREATE TABLE forecast_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_id INTEGER NOT NULL,
    forecast_time TIMESTAMP NOT NULL,
    temperature REAL NOT NULL,
    temp_min REAL,
    temp_max REAL,
    humidity INTEGER,
    description VARCHAR(100),
    wind_speed REAL,
    precipitation_probability REAL,
    FOREIGN KEY (query_id) REFERENCES weather_queries(id) ON DELETE CASCADE
);

-- Create indexes
CREATE INDEX idx_forecast_data_query_id ON forecast_data(query_id);
CREATE INDEX idx_forecast_data_forecast_time ON forecast_data(forecast_time);

-- Initial configuration data
INSERT INTO weather_queries (location_input, location_name, country_code, latitude, longitude)
VALUES ('New York, NY', 'New York', 'US', 40.7128, -74.0060);
```