// Weather App JavaScript

const API_BASE = '';

// DOM Elements
const weatherForm = document.getElementById('weatherForm');
const locationInput = document.getElementById('location');
const currentWeatherBtn = document.getElementById('currentWeatherBtn');
const forecastBtn = document.getElementById('forecastBtn');
const loadHistoryBtn = document.getElementById('loadHistoryBtn');
const infoBtn = document.getElementById('infoBtn');

const loadingDiv = document.getElementById('loading');
const errorDiv = document.getElementById('error');
const currentWeatherDiv = document.getElementById('currentWeather');
const forecastDiv = document.getElementById('forecast');
const queryHistoryDiv = document.getElementById('queryHistory');
const developerInfoDiv = document.getElementById('developerInfo');

// Utility Functions
function showLoading() {
    loadingDiv.classList.remove('hidden');
    hideError();
}

function hideLoading() {
    loadingDiv.classList.add('hidden');
}

function showError(message) {
    errorDiv.textContent = message;
    errorDiv.classList.remove('hidden');
    hideLoading();
}

function hideError() {
    errorDiv.classList.add('hidden');
}

function hideAllResults() {
    currentWeatherDiv.classList.add('hidden');
    forecastDiv.classList.add('hidden');
}

// API Functions
async function fetchCurrentWeather(location) {
    try {
        showLoading();
        hideAllResults();
        
        const response = await fetch(`${API_BASE}/weather/current?location=${encodeURIComponent(location)}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch weather data');
        }
        
        displayCurrentWeather(data);
    } catch (error) {
        showError(`Error fetching current weather: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function fetchForecast(location) {
    try {
        showLoading();
        hideAllResults();
        
        const response = await fetch(`${API_BASE}/weather/forecast?location=${encodeURIComponent(location)}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch forecast data');
        }
        
        displayForecast(data);
    } catch (error) {
        showError(`Error fetching forecast: ${error.message}`);
    } finally {
        hideLoading();
    }
}

async function fetchQueryHistory() {
    try {
        const response = await fetch(`${API_BASE}/weather/queries`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch query history');
        }
        
        displayQueryHistory(data.queries || []);
    } catch (error) {
        showError(`Error fetching query history: ${error.message}`);
    }
}

async function fetchDeveloperInfo() {
    try {
        const response = await fetch(`${API_BASE}/info`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Failed to fetch developer info');
        }
        
        displayDeveloperInfo(data);
    } catch (error) {
        showError(`Error fetching developer info: ${error.message}`);
    }
}

// Display Functions
function displayCurrentWeather(data) {
    const weatherInfo = currentWeatherDiv.querySelector('.weather-info');
    
    weatherInfo.innerHTML = `
        <p><strong>Location:</strong> ${data.location.city}, ${data.location.country}</p>
        <p><strong>Temperature:</strong> ${data.temperature}°C (feels like ${data.feels_like}°C)</p>
        <p><strong>Condition:</strong> ${data.weather.description}</p>
        <p><strong>Humidity:</strong> ${data.humidity}%</p>
        <p><strong>Pressure:</strong> ${data.pressure} hPa</p>
        <p><strong>Wind:</strong> ${data.wind.speed} m/s</p>
        <p><strong>Cloudiness:</strong> ${data.cloudiness}%</p>
        <p><strong>Observation Time:</strong> ${new Date(data.observation_time).toLocaleString()}</p>
    `;
    
    currentWeatherDiv.classList.remove('hidden');
}

function displayForecast(data) {
    const forecastGrid = forecastDiv.querySelector('.forecast-grid');
    
    forecastGrid.innerHTML = data.forecast.map(item => `
        <div class="forecast-item">
            <p><strong>Date:</strong> ${new Date(item.forecast_time).toLocaleDateString()}</p>
            <p><strong>Time:</strong> ${new Date(item.forecast_time).toLocaleTimeString()}</p>
            <p><strong>Temperature:</strong> ${item.temperature}°C (${item.temp_min}°C - ${item.temp_max}°C)</p>
            <p><strong>Condition:</strong> ${item.weather.description}</p>
            <p><strong>Humidity:</strong> ${item.humidity}%</p>
            <p><strong>Wind:</strong> ${item.wind.speed} m/s</p>
        </div>
    `).join('');
    
    forecastDiv.classList.remove('hidden');
}

function displayQueryHistory(queries) {
    if (queries.length === 0) {
        queryHistoryDiv.innerHTML = '<p>No query history found.</p>';
        return;
    }
    
    queryHistoryDiv.innerHTML = queries.map(query => `
        <div class="history-item">
            <p><strong>Location:</strong> ${query.location_input}</p>
            <p><strong>Type:</strong> ${query.query_type}</p>
            <p><strong>Status:</strong> ${query.response_status}</p>
            <p><strong>Time:</strong> ${new Date(query.timestamp).toLocaleString()}</p>
        </div>
    `).join('');
}

function displayDeveloperInfo(data) {
    developerInfoDiv.innerHTML = `
        <p><strong>Developer:</strong> ${data.developer}</p>
        <p><strong>Company:</strong> ${data.company}</p>
        <p><strong>Description:</strong> ${data.description}</p>
        <p><strong>Version:</strong> ${data.version}</p>
    `;
    
    if (developerInfoDiv.classList.contains('hidden')) {
        developerInfoDiv.classList.remove('hidden');
    } else {
        developerInfoDiv.classList.add('hidden');
    }
}

// Event Listeners
weatherForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const location = locationInput.value.trim();
    if (location) {
        fetchCurrentWeather(location);
    }
});

forecastBtn.addEventListener('click', () => {
    const location = locationInput.value.trim();
    if (location) {
        fetchForecast(location);
    } else {
        showError('Please enter a location first.');
    }
});

loadHistoryBtn.addEventListener('click', () => {
    fetchQueryHistory();
});

infoBtn.addEventListener('click', () => {
    fetchDeveloperInfo();
});

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Weather App initialized');
});