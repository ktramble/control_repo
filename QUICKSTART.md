# Solar Detection App - Quick Start Guide

Get up and running with the Solar Panel Detection Application in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Get Google Maps API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable these APIs:
   - Maps Static API
   - Geocoding API
   - Places API (optional)
4. Create credentials → API Key
5. Copy your API key

## Step 3: Set Your API Key

### On Linux/Mac:
```bash
export GOOGLE_MAPS_API_KEY="your-api-key-here"
```

### On Windows (Command Prompt):
```cmd
set GOOGLE_MAPS_API_KEY=your-api-key-here
```

### On Windows (PowerShell):
```powershell
$env:GOOGLE_MAPS_API_KEY="your-api-key-here"
```

## Step 4: Run Your First Analysis

### Analyze a single address:

```bash
python -m solar_detection_app analyze-address "1600 Amphitheatre Parkway, Mountain View, CA"
```

You should see output like:

```
============================================================
Analysis Results for: 1600 Amphitheatre Pkwy, Mountain View, CA
============================================================
Coordinates: (37.422408, -122.084068)
Has Solar Panels: Yes
Confidence: 87.45%
Number of Panels Detected: 3
============================================================
```

### Scan a neighborhood:

```bash
python -m solar_detection_app scan-area \
    --address "Downtown, San Francisco, CA" \
    --radius 200 \
    --spacing 50
```

This will scan a 200-meter radius and analyze properties on a 50-meter grid.

## Step 5: Export Results

### Export to CSV:

```bash
python -m solar_detection_app export --format csv --output my_results.csv
```

### View in Excel/Google Sheets:
Open `my_results.csv` in your spreadsheet application to see all addresses without solar panels.

## Step 6: View Statistics

```bash
python -m solar_detection_app stats
```

See how many properties have been analyzed and the solar adoption rate.

## Common Use Cases

### For Solar Sales Teams:

```bash
# 1. Scan target neighborhoods
python -m solar_detection_app scan-area --address "Target Neighborhood" --radius 500

# 2. Export leads
python -m solar_detection_app export --format csv --output leads.csv

# 3. Import leads.csv into your CRM
```

### For Researchers:

```bash
# 1. Analyze multiple areas
python -m solar_detection_app scan-area --address "Area 1" --radius 1000
python -m solar_detection_app scan-area --address "Area 2" --radius 1000

# 2. Get statistics
python -m solar_detection_app stats

# 3. Export all data for analysis
python -m solar_detection_app export --format json --all
```

## Tips for Best Results

1. **Use specific addresses** for center points when scanning areas
2. **Start with smaller radii** (100-200m) to test before scaling up
3. **Adjust grid spacing** based on property density:
   - Urban areas: 25-50m spacing
   - Suburban areas: 50-100m spacing
   - Rural areas: 100-200m spacing
4. **Save images** for manual verification: add `--save-images` flag
5. **Check API costs** at [Google Maps Pricing](https://cloud.google.com/maps-platform/pricing)

## Troubleshooting

### "No API key provided"
- Make sure you set the environment variable
- Or use: `--api-key YOUR_KEY` with each command

### "Geocoding failed"
- Check your address format
- Make sure Geocoding API is enabled
- Verify API key has proper permissions

### "No homes found"
- Try a different area
- Increase the radius
- Decrease grid spacing for more coverage

## Next Steps

- Read the full [README.md](solar_detection_app/README.md) for detailed documentation
- Customize settings in `solar_detection_app/config.py`
- Explore the database: `solar_detection_app/output/solar_analysis.db`
- Review logs: `solar_detection.log`

## Need Help?

Check the main README.md file for:
- Advanced configuration options
- API cost estimates
- Detection algorithm details
- Full command reference

Happy solar detecting! ☀️
