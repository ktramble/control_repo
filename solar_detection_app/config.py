"""
Configuration settings for the Solar Detection Application
"""

import os
from pathlib import Path

# API Keys (set via environment variables)
GOOGLE_MAPS_API_KEY = os.getenv('GOOGLE_MAPS_API_KEY', '')
GOOGLE_EARTH_ENGINE_KEY = os.getenv('GOOGLE_EARTH_ENGINE_KEY', '')

# Application settings
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
OUTPUT_DIR = BASE_DIR / 'output'
MODELS_DIR = BASE_DIR / 'models'

# Detection parameters
SOLAR_PANEL_CONFIDENCE_THRESHOLD = 0.7
IMAGE_SIZE = (640, 640)
BATCH_SIZE = 8

# Google Maps settings
MAPS_ZOOM_LEVEL = 20  # Maximum zoom for best resolution
SATELLITE_VIEW = True

# Output settings
OUTPUT_FORMAT = 'csv'  # Options: csv, json, sqlite
DATABASE_PATH = OUTPUT_DIR / 'solar_analysis.db'
CSV_OUTPUT_PATH = OUTPUT_DIR / 'homes_without_solar.csv'

# Area scanning settings
SCAN_RADIUS_METERS = 100  # Radius to scan around a central point
GRID_SPACING_METERS = 50  # Distance between grid points

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
