# Control Repository

This repository contains infrastructure configuration and applications.

## Projects

### Solar Panel Detection Application

A powerful computer vision application that analyzes aerial imagery from Google Maps to identify homes without solar panels. Perfect for solar installation companies to identify potential customers and for research on solar adoption rates.

**Location:** `solar_detection_app/`

**Quick Start:**
```bash
# Install dependencies
pip install -r requirements.txt

# Set your Google Maps API key
export GOOGLE_MAPS_API_KEY="your-api-key-here"

# Analyze an address
python -m solar_detection_app analyze-address "123 Main St, City, State"

# Scan an area
python -m solar_detection_app scan-area --address "Downtown, City" --radius 500

# Export results
python -m solar_detection_app export --format csv
```

**Documentation:**
- [Full README](solar_detection_app/README.md) - Complete documentation
- [Quick Start Guide](QUICKSTART.md) - Get started in 5 minutes
- [Examples](solar_detection_app/examples/) - Code examples

**Features:**
- Automated solar panel detection using computer vision
- Google Maps integration for satellite imagery
- Address extraction and geocoding
- Area scanning capabilities
- SQLite database storage
- CSV/JSON export
- Statistics and reporting

For more information, see the [Solar Detection App README](solar_detection_app/README.md).
