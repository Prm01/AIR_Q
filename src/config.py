CITIES = {
    "Delhi": {"lat": 28.6139, "lon": 77.2090, "state": "Delhi", "lang": "Hindi"},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "state": "Maharashtra", "lang": "Marathi"},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639, "state": "West Bengal", "lang": "Bengali"},
    "Bengaluru": {"lat": 12.9716, "lon": 77.5946, "state": "Karnataka", "lang": "Kannada"},
    "Chennai": {"lat": 13.0827, "lon": 80.2707, "state": "Tamil Nadu", "lang": "Tamil"},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867, "state": "Telangana", "lang": "Telugu"},
    "Pune": {"lat": 18.5204, "lon": 73.8567, "state": "Maharashtra", "lang": "Marathi"},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714, "state": "Gujarat", "lang": "Gujarati"},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462, "state": "Uttar Pradesh", "lang": "Hindi"},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873, "state": "Rajasthan", "lang": "Hindi"},
}

AQI_BREAKPOINTS = [
    (0, 50, "Good", "#00e400"),
    (51, 100, "Satisfactory", "#ffff00"),
    (101, 200, "Moderate", "#ff7e00"),
    (201, 300, "Poor", "#ff0000"),
    (301, 400, "Very Poor", "#99004c"),
    (401, 500, "Severe", "#7e0023"),
]

POLLUTANT_THRESHOLDS = {
    "PM2.5": {"good": 30, "moderate": 60, "poor": 90, "severe": 120},
    "PM10": {"good": 50, "moderate": 100, "poor": 250, "severe": 350},
    "NO2": {"good": 40, "moderate": 80, "poor": 180, "severe": 280},
    "CO": {"good": 1.0, "moderate": 2.0, "poor": 10.0, "severe": 17.0},
    "O3": {"good": 50, "moderate": 100, "poor": 168, "severe": 208},
    "SO2": {"good": 40, "moderate": 80, "poor": 380, "severe": 800},
}

SEASONS = {
    "Winter": [12, 1, 2],
    "Summer": [3, 4, 5],
    "Monsoon": [6, 7, 8, 9],
    "Post-Monsoon": [10, 11],
}

SOURCE_CATEGORIES = [
    "Traffic Emissions",
    "Industrial Stack",
    "Construction Dust",
    "Biomass Burning",
    "Crop Residue",
    "Domestic Cooking",
    "Diesel Generators",
    "Landfill Fires",
    "Secondary Aerosols",
    "Dust (Road/Soil)",
]
