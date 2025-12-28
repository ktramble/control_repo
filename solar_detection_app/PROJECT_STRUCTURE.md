# Solar Detection App - Project Structure

```
solar_detection_app/
│
├── __init__.py                 # Package initialization
├── __main__.py                 # Entry point for running as module
├── README.md                   # Complete documentation
├── PROJECT_STRUCTURE.md        # This file
│
├── config.py                   # Configuration settings and constants
├── solar_detector.py           # Core solar panel detection logic
├── maps_integration.py         # Google Maps API integration
├── database.py                 # SQLite database management
├── analyzer.py                 # Main analysis orchestration
├── cli.py                      # Command-line interface
│
├── models/                     # Directory for ML models (future)
│   └── (empty - for future ML model files)
│
├── utils/                      # Utility modules
│   ├── __init__.py
│   └── visualization.py        # Visualization and reporting utilities
│
├── examples/                   # Usage examples
│   ├── __init__.py
│   └── basic_usage.py          # Python API usage examples
│
├── data/                       # Data storage (created at runtime)
│   └── (satellite images saved here)
│
└── output/                     # Output files (created at runtime)
    ├── solar_analysis.db       # SQLite database
    ├── homes_without_solar.csv # CSV exports
    └── homes_without_solar.json # JSON exports

Root Directory:
├── requirements.txt            # Python dependencies
├── setup.py                    # Package installation script
├── .env.example                # Environment variable template
├── .gitignore                  # Git ignore rules
├── QUICKSTART.md               # Quick start guide
└── README.md                   # Main repository README
```

## Module Descriptions

### Core Modules

#### `config.py`
- Centralized configuration management
- Environment variable handling
- Default settings for detection, scanning, and output
- Directory path management

#### `solar_detector.py`
- **Class:** `SolarPanelDetector`
- Computer vision-based solar panel detection
- Multiple detection methods:
  - Color-based detection (HSV analysis)
  - CV-based detection (contour and shape analysis)
  - Edge-based detection (Canny + Hough transform)
- Weighted voting system for confidence scoring
- Bounding box generation and merging

#### `maps_integration.py`
- **Class:** `GoogleMapsClient`
- Google Maps API wrapper
- Satellite imagery retrieval
- Forward geocoding (address → coordinates)
- Reverse geocoding (coordinates → address)
- Grid coordinate generation for area scanning
- Rate limiting and error handling

#### `database.py`
- **Class:** `SolarDatabase`
- SQLite database operations
- Property storage and retrieval
- Statistics calculation
- Export to CSV and JSON
- Database schema management

#### `analyzer.py`
- **Class:** `SolarAnalyzer`
- Main application orchestrator
- Coordinates detector, maps client, and database
- Methods:
  - `analyze_address()` - Single address analysis
  - `analyze_coordinates()` - Coordinate-based analysis
  - `scan_area()` - Area scanning with grid
  - `export_results()` - Data export
  - `get_statistics()` - Analytics

#### `cli.py`
- Command-line interface implementation
- Argument parsing and validation
- Command handlers for all operations
- User-friendly output formatting
- Error handling and logging

### Utility Modules

#### `utils/visualization.py`
- Image annotation with bounding boxes
- Detection result visualization
- HTML report generation
- Side-by-side comparison views

### Examples

#### `examples/basic_usage.py`
- Demonstrates programmatic API usage
- Example workflows for common tasks
- Reference implementation patterns

## Data Flow

```
1. User Input (CLI or API)
   ↓
2. Analyzer (analyzer.py)
   ↓
3. Maps Client (maps_integration.py)
   ├── Fetch satellite image
   └── Geocode address
   ↓
4. Detector (solar_detector.py)
   ├── Analyze image
   ├── Detect solar panels
   └── Generate confidence score
   ↓
5. Database (database.py)
   ├── Store results
   └── Generate statistics
   ↓
6. Output
   ├── Console display
   ├── Database storage
   └── File export (CSV/JSON)
```

## Key Design Patterns

### Context Manager Pattern
All main classes support context managers for proper resource cleanup:
```python
with SolarAnalyzer() as analyzer:
    results = analyzer.analyze_address("123 Main St")
```

### Strategy Pattern
Multiple detection strategies are combined for robust results:
- Color-based detection
- Contour-based detection
- Edge-based detection

### Repository Pattern
Database class abstracts all data access operations.

### Facade Pattern
Analyzer class provides simple interface to complex subsystems.

## Configuration Options

Located in `config.py`:

**Detection Parameters:**
- `SOLAR_PANEL_CONFIDENCE_THRESHOLD` - Minimum confidence for positive detection
- `IMAGE_SIZE` - Satellite image dimensions

**API Settings:**
- `GOOGLE_MAPS_API_KEY` - API authentication
- `MAPS_ZOOM_LEVEL` - Imagery zoom level (1-21)

**Scanning Settings:**
- `SCAN_RADIUS_METERS` - Default scan area radius
- `GRID_SPACING_METERS` - Distance between scan points

**Output Settings:**
- `OUTPUT_FORMAT` - Default export format
- `DATABASE_PATH` - Database file location
- `CSV_OUTPUT_PATH` - CSV export location

## Extension Points

### Adding New Detection Methods

Add a new method to `SolarPanelDetector` class:
```python
def _custom_detection(self, image: np.ndarray) -> Dict:
    # Your detection logic
    return {'confidence': score, 'bounding_boxes': boxes}
```

Update `detect_solar_panels()` to include your method in weighted voting.

### Adding New Data Sources

Subclass or extend `GoogleMapsClient` to support other imagery providers.

### Adding New Export Formats

Add methods to `SolarDatabase`:
```python
def export_to_excel(self, output_path):
    # Excel export logic
```

### Adding ML Models

Place trained models in `models/` directory and load them in `solar_detector.py`:
```python
def _initialize_detector(self):
    model_path = MODELS_DIR / 'solar_detector.pth'
    self.model = load_model(model_path)
```

## Testing Strategy

Future test structure:
```
tests/
├── test_detector.py          # Solar detector tests
├── test_maps_integration.py  # API integration tests
├── test_database.py           # Database tests
├── test_analyzer.py           # Integration tests
└── fixtures/                  # Test data
    └── sample_images/
```

## Logging

Logs are written to:
- Console (INFO level and above)
- `solar_detection.log` file (all levels)

Configure logging in your application:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Performance Considerations

- **API Rate Limiting:** Built-in delays prevent API throttling
- **Batch Processing:** Area scans include small delays between requests
- **Image Caching:** Consider implementing caching for repeated analyses
- **Database Indexing:** Indexes on `has_solar` and `address` for fast queries

## Security Considerations

- **API Key Protection:** Never commit API keys to version control
- **Environment Variables:** Use `.env` files (not tracked by git)
- **Input Validation:** All user inputs are validated
- **SQL Injection Prevention:** Uses parameterized queries

## Future Enhancements

Potential improvements:
- Machine learning model integration (YOLO, ResNet)
- Web interface (Flask/Django)
- Real-time processing
- Batch job queue system
- Advanced reporting and analytics
- Integration with CRM systems
- Mobile application
- Multi-source imagery support (Bing, Mapbox, etc.)
