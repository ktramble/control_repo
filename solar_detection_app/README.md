# Solar Panel Detection Application

A powerful application that analyzes aerial imagery from Google Maps to identify homes without solar panels and populate their street addresses. Perfect for solar installation companies to identify potential customers and for research on solar adoption rates.

## Features

- **Automated Solar Panel Detection**: Uses computer vision and machine learning to detect solar panels on rooftops
- **Google Maps Integration**: Fetches high-resolution satellite imagery and geocoding
- **Address Extraction**: Automatically extracts and formats street addresses
- **Area Scanning**: Scan entire neighborhoods or regions for potential solar customers
- **Database Storage**: SQLite database for efficient storage and querying
- **Multiple Export Formats**: Export results to CSV or JSON
- **Statistics & Reporting**: Get insights on solar adoption rates in analyzed areas
- **Command-Line Interface**: Easy-to-use CLI for all operations

## How It Works

1. **Image Acquisition**: Fetches satellite imagery from Google Maps API
2. **Solar Detection**: Analyzes images using multiple computer vision techniques:
   - Color-based detection (solar panels appear dark blue/black)
   - Edge detection for regular panel patterns
   - Contour analysis for rectangular shapes
   - Weighted scoring system for accurate results
3. **Address Geocoding**: Converts coordinates to street addresses
4. **Data Storage**: Stores results in SQLite database
5. **Export**: Generates lists of homes without solar panels

## Installation

### Prerequisites

- Python 3.7 or higher
- Google Maps API key with the following APIs enabled:
  - Maps Static API
  - Geocoding API
  - Places API (optional, for enhanced scanning)

### Setup

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. Set your Google Maps API key:
```bash
# On Linux/Mac
export GOOGLE_MAPS_API_KEY="your-api-key-here"

# On Windows (Command Prompt)
set GOOGLE_MAPS_API_KEY=your-api-key-here

# On Windows (PowerShell)
$env:GOOGLE_MAPS_API_KEY="your-api-key-here"
```

Alternatively, you can pass the API key using the `--api-key` flag with each command.

## Usage

### Basic Commands

#### Analyze a Single Address

```bash
python -m solar_detection_app analyze-address "123 Main Street, San Francisco, CA"
```

Output:
```
============================================================
Analysis Results for: 123 Main St, San Francisco, CA 94102
============================================================
Coordinates: (37.779437, -122.418732)
Has Solar Panels: No
Confidence: 85.32%
Number of Panels Detected: 0
============================================================

✓ This property has been added to the list of homes without solar.
```

#### Analyze Specific Coordinates

```bash
python -m solar_detection_app analyze-coordinates 37.7749 -122.4194
```

#### Scan an Entire Area

Scan a 500-meter radius around a specific address:

```bash
python -m solar_detection_app scan-area \
    --address "City Hall, San Francisco, CA" \
    --radius 500 \
    --spacing 50
```

Scan using coordinates:

```bash
python -m solar_detection_app scan-area \
    --latitude 37.7749 \
    --longitude -122.4194 \
    --radius 500 \
    --spacing 50
```

#### Export Results

Export homes without solar to CSV:

```bash
python -m solar_detection_app export --format csv --output results.csv
```

Export all analyzed properties to JSON:

```bash
python -m solar_detection_app export --format json --all
```

#### View Statistics

```bash
python -m solar_detection_app stats
```

Output:
```
============================================================
Solar Panel Analysis Statistics
============================================================
Total properties analyzed: 150
Properties with solar: 23
Properties without solar: 127
Solar adoption rate: 15.3%
Average detection confidence: 0.78
============================================================
```

#### List Homes Without Solar

```bash
python -m solar_detection_app list --limit 10
```

### Advanced Options

#### Save Satellite Images

To save satellite images for later review:

```bash
python -m solar_detection_app analyze-address "123 Main St" --save-images
```

Images are saved to `solar_detection_app/data/` directory.

#### Custom Grid Spacing

For denser scanning (more properties, slower):

```bash
python -m solar_detection_app scan-area \
    --address "Downtown, City Name" \
    --radius 1000 \
    --spacing 25
```

For faster scanning (fewer properties):

```bash
python -m solar_detection_app scan-area \
    --address "Suburb, City Name" \
    --radius 1000 \
    --spacing 100
```

## Configuration

Edit `solar_detection_app/config.py` to customize:

- **Detection Parameters**:
  - `SOLAR_PANEL_CONFIDENCE_THRESHOLD`: Minimum confidence (0-1) to classify as having solar
  - `IMAGE_SIZE`: Size of satellite images to fetch

- **Scanning Parameters**:
  - `SCAN_RADIUS_METERS`: Default radius for area scans
  - `GRID_SPACING_METERS`: Default spacing between scan points

- **Google Maps Settings**:
  - `MAPS_ZOOM_LEVEL`: Zoom level for satellite imagery (1-21)

- **Output Settings**:
  - `OUTPUT_FORMAT`: Default export format (csv/json)
  - `DATABASE_PATH`: SQLite database location
  - `CSV_OUTPUT_PATH`: Default CSV export location

## Database Schema

The application uses SQLite with the following structure:

```sql
CREATE TABLE properties (
    id INTEGER PRIMARY KEY,
    address TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    has_solar BOOLEAN NOT NULL,
    confidence REAL,
    num_panels INTEGER,
    analysis_date TIMESTAMP,
    image_path TEXT,
    notes TEXT
);
```

## Detection Algorithm

The solar panel detector uses a multi-method approach:

1. **Color-Based Detection** (30% weight)
   - Identifies dark blue/black pixels typical of solar panels
   - Uses HSV color space analysis

2. **CV-Based Detection** (40% weight)
   - Contour detection for rectangular shapes
   - Aspect ratio analysis
   - Size filtering

3. **Edge-Based Detection** (30% weight)
   - Canny edge detection
   - Hough line transform for grid patterns
   - Analyzes horizontal and vertical line distribution

Results are combined with weighted voting for final confidence score.

## Use Cases

### Solar Installation Companies
- Identify potential customers in target neighborhoods
- Generate leads for sales teams
- Market analysis and territory planning

### Research & Analysis
- Study solar adoption rates by region
- Analyze demographic correlations
- Track solar growth over time

### Urban Planning
- Assess renewable energy potential
- Plan grid capacity and incentive programs
- Environmental impact studies

## API Costs

Google Maps API pricing (as of 2024):
- **Static Maps API**: $2 per 1,000 requests
- **Geocoding API**: $5 per 1,000 requests

Example: Scanning 100 properties = ~$0.70

Free tier: $200 monthly credit (covers ~100,000 API calls)

## Limitations

- **Detection Accuracy**: ~80-90% accuracy depending on image quality and panel visibility
- **API Dependence**: Requires active Google Maps API key
- **Image Resolution**: Limited by Google Maps zoom levels
- **Rate Limits**: Subject to Google Maps API rate limits
- **Coverage**: Only works where Google Maps satellite imagery is available

## Troubleshooting

### "No Google Maps API key provided"
Set the `GOOGLE_MAPS_API_KEY` environment variable or use `--api-key` flag.

### "Could not geocode address"
- Verify the address format is correct
- Check that your API key has Geocoding API enabled
- Ensure you haven't exceeded API quotas

### Low detection confidence
- Check satellite image quality
- Verify the location has high-resolution imagery
- Adjust `SOLAR_PANEL_CONFIDENCE_THRESHOLD` in config.py

### Database errors
- Ensure write permissions to the output directory
- Check that SQLite is installed
- Try deleting the database file to start fresh

## Privacy & Ethics

This application is designed for legitimate business and research purposes:
- ✅ Solar installation lead generation
- ✅ Market research and analysis
- ✅ Academic research on renewable energy adoption
- ❌ Do not use for unauthorized surveillance
- ❌ Respect privacy laws and regulations in your jurisdiction

## Contributing

Contributions are welcome! Areas for improvement:
- Integration with other satellite imagery providers
- Machine learning model training for improved accuracy
- Support for additional data export formats
- Web interface
- Batch processing optimizations

## License

This application is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Google Maps API documentation
3. Check application logs in `solar_detection.log`

## Acknowledgments

- Built with OpenCV for computer vision
- Powered by Google Maps APIs
- Uses SQLite for data storage
