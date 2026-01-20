// ============================================================================
// SALT PRODUCTION FORECAST - FRONTEND JAVASCRIPT
// ============================================================================

const API_URL = 'http://127.0.0.1:8001';  // Updated to match server port
let regions = [];
let currentRegionId = null;
let currentForecastData = null;

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing app...');
    checkApiHealth();
    loadRegions();
});

// ============================================================================
// API CALLS
// ============================================================================

/**
 * Check if backend API is running
 */
async function checkApiHealth() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        document.getElementById('apiStatus').innerHTML = '✅ Connected';
        document.getElementById('apiStatus').style.color = '#4CAF50';
    } catch (error) {
        document.getElementById('apiStatus').innerHTML = '❌ Disconnected';
        document.getElementById('apiStatus').style.color = '#F44336';
        console.error('API health check failed:', error);
    }
}

/**
 * Load all regions from backend
 */
async function loadRegions() {
    try {
        const response = await fetch(`${API_URL}/regions`);
        const data = await response.json();
        regions = data.regions;
        
        // Populate select dropdown
        const select = document.getElementById('regionSelect');
        regions.forEach(region => {
            const option = document.createElement('option');
            option.value = region.id;
            option.textContent = `${region.name} (${region.latitude.toFixed(2)}°, ${region.longitude.toFixed(2)}°)`;
            select.appendChild(option);
        });
        
        console.log('Regions loaded:', regions);
    } catch (error) {
        showError('Failed to load regions: ' + error.message);
        console.error('Error loading regions:', error);
    }
}

/**
 * Fetch 5-day weather forecast
 */
async function fetchWeather() {
    if (!currentRegionId) {
        showError('Please select a region first');
        return;
    }

    const weatherBtn = document.getElementById('weatherBtn');
    const weatherLoading = document.getElementById('weatherLoading');
    const weatherContent = document.getElementById('weatherContent');
    
    weatherBtn.disabled = true;
    weatherLoading.style.display = 'block';
    weatherContent.style.display = 'none';

    try {
        const response = await fetch(`${API_URL}/weather/${currentRegionId}`);
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const data = await response.json();
        currentForecastData = data.forecast_data;
        
        // Display forecast summary
        document.getElementById('forecastSummary').textContent = data.forecast_summary;
        
        // Display warnings
        const warningsList = document.getElementById('warningsList');
        warningsList.innerHTML = '';
        if (data.warnings.length === 0) {
            warningsList.innerHTML = '<p style="color: #4CAF50; border-left-color: #4CAF50;">✅ No warnings - Optimal conditions!</p>';
        } else {
            data.warnings.forEach(warning => {
                const p = document.createElement('p');
                p.textContent = warning;
                warningsList.appendChild(p);
            });
        }
        
        // Display 5-day forecast
        const forecastDays = document.getElementById('forecastDays');
        forecastDays.innerHTML = '';
        for (let i = 1; i <= 5; i++) {
            const dayKey = `day_${i}`;
            if (data.forecast_data[dayKey]) {
                const dayData = data.forecast_data[dayKey];
                const dayCard = createDayCard(dayKey, dayData);
                forecastDays.appendChild(dayCard);
            }
        }
        
        weatherContent.style.display = 'block';
        
        // Enable prediction button
        document.getElementById('predictBtn').disabled = false;
        document.getElementById('regionHistoryBtn').disabled = false;
        
        console.log('Weather fetched successfully');
    } catch (error) {
        showError('Failed to fetch weather: ' + error.message);
        console.error('Error fetching weather:', error);
    } finally {
        weatherBtn.disabled = false;
        weatherLoading.style.display = 'none';
    }
}

/**
 * Make production prediction
 */
async function makePrediction() {
    if (!currentRegionId || !currentForecastData) {
        showError('Please fetch weather data first');
        return;
    }

    const predictBtn = document.getElementById('predictBtn');
    const predictionLoading = document.getElementById('predictionLoading');
    const predictionContent = document.getElementById('predictionContent');
    
    predictBtn.disabled = true;
    predictionLoading.style.display = 'block';
    predictionContent.style.display = 'none';

    try {
        const requestBody = {
            region_id: currentRegionId,
            forecast_data: extractForecastFeatures(currentForecastData)
        };

        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody)
        });
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Display prediction box
        const predictionBox = document.getElementById('predictionBox');
        const isPredictionIncrease = data.prediction === 1;
        predictionBox.className = isPredictionIncrease ? 'prediction-box prediction-increase' : 'prediction-box prediction-decrease';
        predictionBox.innerHTML = `
            <div class="emoji">${isPredictionIncrease ? '📈' : '📉'}</div>
            <div>${data.prediction_label}</div>
            <div style="font-size: 1rem; margin-top: 10px; opacity: 0.9;">
                ${(data.probability * 100).toFixed(1)}% Confidence
            </div>
        `;
        
        // Display prediction details
        document.getElementById('predRegion').textContent = data.region_name;
        document.getElementById('predLabel').textContent = `${data.prediction_label} (${data.prediction})`;
        document.getElementById('predProb').textContent = `${(data.probability * 100).toFixed(2)}%`;
        document.getElementById('predConfidence').textContent = data.confidence;
        
        // Display reasoning
        document.getElementById('predReasoning').textContent = data.reasoning;
        
        predictionContent.style.display = 'block';
        
        console.log('Prediction made successfully:', data);
    } catch (error) {
        showError('Failed to make prediction: ' + error.message);
        console.error('Error making prediction:', error);
    } finally {
        predictBtn.disabled = false;
        predictionLoading.style.display = 'none';
    }
}

/**
 * Get prediction history for selected region
 */
async function getRegionHistory() {
    if (!currentRegionId) {
        showError('Please select a region first');
        return;
    }

    const historyLoading = document.getElementById('historyLoading');
    const historyContent = document.getElementById('historyContent');
    
    historyLoading.style.display = 'block';
    historyContent.style.display = 'none';
    document.getElementById('historyTitle').textContent = `Prediction History - ${findRegionName(currentRegionId)}`;

    try {
        const response = await fetch(`${API_URL}/history/${currentRegionId}`);
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const data = await response.json();
        displayHistory(data.predictions);
        
        historyContent.style.display = 'block';
        console.log('Region history loaded:', data);
    } catch (error) {
        showError('Failed to load history: ' + error.message);
        console.error('Error loading history:', error);
    } finally {
        historyLoading.style.display = 'none';
    }
}

/**
 * Get all predictions from all regions
 */
async function getAllHistory() {
    const historyLoading = document.getElementById('historyLoading');
    const historyContent = document.getElementById('historyContent');
    
    historyLoading.style.display = 'block';
    historyContent.style.display = 'none';
    document.getElementById('historyTitle').textContent = 'All Predictions';

    try {
        const response = await fetch(`${API_URL}/history`);
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const data = await response.json();
        displayHistory(data.predictions);
        
        historyContent.style.display = 'block';
        console.log('All history loaded:', data);
    } catch (error) {
        showError('Failed to load history: ' + error.message);
        console.error('Error loading history:', error);
    } finally {
        historyLoading.style.display = 'none';
    }
}

// ============================================================================
// UI HELPERS
// ============================================================================

/**
 * Update region info when selection changes
 */
function updateRegionInfo() {
    const regionId = parseInt(document.getElementById('regionSelect').value);
    
    if (!regionId) {
        document.getElementById('regionInfo').style.display = 'none';
        document.getElementById('weatherBtn').disabled = true;
        document.getElementById('predictBtn').disabled = true;
        currentRegionId = null;
        return;
    }
    
    currentRegionId = regionId;
    const region = regions.find(r => r.id === regionId);
    
    if (region) {
        document.getElementById('regionName').textContent = region.name;
        document.getElementById('regionDescription').textContent = region.description;
        document.getElementById('regionCoords').textContent = `${region.latitude.toFixed(4)}°, ${region.longitude.toFixed(4)}°`;
        document.getElementById('regionSaltType').textContent = region.salt_type;
        document.getElementById('regionFocusArea').textContent = region.focus_area;
        document.getElementById('regionInfo').style.display = 'block';
        document.getElementById('weatherBtn').disabled = false;
    }
}

/**
 * Create a day forecast card element
 */
function createDayCard(dayKey, dayData) {
    const card = document.createElement('div');
    card.className = 'day-card';
    card.innerHTML = `
        <h4>📅 ${dayKey.replace('_', ' ').toUpperCase()} (${dayData.date})</h4>
        <p><span>🌡️ Temp Max:</span> <strong>${dayData.temp_max}°C</strong></p>
        <p><span>🌡️ Temp Min:</span> <strong>${dayData.temp_min}°C</strong></p>
        <p><span>🌡️ Temp Mean:</span> <strong>${dayData.temp_mean}°C</strong></p>
        <p><span>💧 Humidity:</span> <strong>${dayData.humidity}%</strong></p>
        <p><span>💨 Wind Speed:</span> <strong>${dayData.wind_speed} km/h</strong></p>
        <p><span>🧭 Wind Dir:</span> <strong>${dayData.wind_direction}°</strong></p>
        <p><span>🌧️ Precipitation:</span> <strong>${dayData.precipitation}mm</strong></p>
    `;
    return card;
}

/**
 * Display prediction history
 */
function displayHistory(predictions) {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = '';
    
    if (predictions.length === 0) {
        historyList.innerHTML = '<p style="color: #999; text-align: center; padding: 20px;">No predictions yet</p>';
        return;
    }
    
    predictions.forEach(pred => {
        const item = document.createElement('div');
        item.className = 'history-item';
        const label = pred.prediction_label === 'INCREASE' ? 'increase' : 'decrease';
        item.innerHTML = `
            <p>
                <strong>${pred.region_name}</strong>
                <span class="prediction-label ${label}">${pred.prediction_label}</span>
            </p>
            <p>Probability: ${(pred.probability * 100).toFixed(2)}%</p>
            <p>Confidence: ${pred.confidence}</p>
            <p>Date: ${new Date(pred.prediction_date).toLocaleString()}</p>
            ${pred.reasoning ? `<p>Reason: ${pred.reasoning}</p>` : ''}
        `;
        historyList.appendChild(item);
    });
}

/**
 * Extract 7 features from forecast data
 */
function extractForecastFeatures(forecastData) {
    // Get data from all 5 days
    const days = [];
    for (let i = 1; i <= 5; i++) {
        const dayKey = `day_${i}`;
        if (forecastData[dayKey]) {
            days.push(forecastData[dayKey]);
        }
    }
    
    if (days.length === 0) {
        throw new Error('No valid forecast data');
    }
    
    // Calculate aggregates
    const windSpeeds = days.map(d => d.wind_speed);
    const humidities = days.map(d => d.humidity);
    const precips = days.map(d => d.precipitation);
    const tempMaxs = days.map(d => d.temp_max);
    const tempMeans = days.map(d => d.temp_mean);
    const tempMins = days.map(d => d.temp_min);
    const windDirs = days.map(d => d.wind_direction);
    
    return {
        wind_speed_10m_max: average(windSpeeds),
        relative_humidity_2m_mean: average(humidities),
        precipitation_sum: sum(precips),
        temperature_2m_max: average(tempMaxs),
        temperature_2m_mean: average(tempMeans),
        temperature_2m_min: average(tempMins),
        wind_direction_10m_dominant: average(windDirs)
    };
}

/**
 * Find region name by ID
 */
function findRegionName(regionId) {
    const region = regions.find(r => r.id === regionId);
    return region ? region.name : 'Unknown Region';
}

/**
 * Calculate average of array
 */
function average(arr) {
    if (arr.length === 0) return 0;
    return arr.reduce((a, b) => a + b, 0) / arr.length;
}

/**
 * Calculate sum of array
 */
function sum(arr) {
    return arr.reduce((a, b) => a + b, 0);
}

/**
 * Show error message
 */
function showError(message) {
    // Create error message that appears at the top
    const existingError = document.querySelector('.error');
    if (existingError) {
        existingError.remove();
    }
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error';
    errorDiv.innerHTML = `❌ ${message}`;
    
    const mainContent = document.querySelector('.main-content');
    mainContent.insertBefore(errorDiv, mainContent.firstChild);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
    
    console.error(message);
}

/**
 * Show success message
 */
function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.className = 'success';
    successDiv.innerHTML = `✅ ${message}`;
    
    const mainContent = document.querySelector('.main-content');
    mainContent.insertBefore(successDiv, mainContent.firstChild);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        successDiv.remove();
    }, 5000);
}

// ============================================================================
// CONSOLE LOGGING
// ============================================================================

console.log('🌾 Salt Production Forecast - Frontend v1.0.0');
console.log('API Endpoint: ' + API_URL);