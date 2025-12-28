"""
Command-Line Interface for Solar Detection Application

Provides easy-to-use commands for analyzing properties and exporting results.
"""

import argparse
import sys
import logging
from pathlib import Path
from typing import Optional

from .analyzer import SolarAnalyzer
from .config import (
    GOOGLE_MAPS_API_KEY,
    SCAN_RADIUS_METERS,
    GRID_SPACING_METERS,
    CSV_OUTPUT_PATH
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('solar_detection.log')
    ]
)

logger = logging.getLogger(__name__)


def analyze_address_command(args):
    """Handle the analyze-address command."""
    with SolarAnalyzer(api_key=args.api_key) as analyzer:
        result = analyzer.analyze_address(args.address, save_image=args.save_images)

        if result:
            print(f"\n{'='*60}")
            print(f"Analysis Results for: {result['address']}")
            print(f"{'='*60}")
            print(f"Coordinates: ({result['latitude']:.6f}, {result['longitude']:.6f})")
            print(f"Has Solar Panels: {'Yes' if result['has_solar'] else 'No'}")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"Number of Panels Detected: {result['num_panels']}")
            print(f"{'='*60}\n")

            if not result['has_solar']:
                print("✓ This property has been added to the list of homes without solar.")
        else:
            print(f"Error: Could not analyze address '{args.address}'")
            sys.exit(1)


def analyze_coordinates_command(args):
    """Handle the analyze-coordinates command."""
    with SolarAnalyzer(api_key=args.api_key) as analyzer:
        result = analyzer.analyze_coordinates(
            args.latitude, args.longitude,
            save_image=args.save_images
        )

        if result:
            print(f"\n{'='*60}")
            print(f"Analysis Results")
            print(f"{'='*60}")
            print(f"Address: {result['address']}")
            print(f"Coordinates: ({result['latitude']:.6f}, {result['longitude']:.6f})")
            print(f"Has Solar Panels: {'Yes' if result['has_solar'] else 'No'}")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"Number of Panels Detected: {result['num_panels']}")
            print(f"{'='*60}\n")

            if not result['has_solar']:
                print("✓ This property has been added to the list of homes without solar.")
        else:
            print(f"Error: Could not analyze coordinates")
            sys.exit(1)


def scan_area_command(args):
    """Handle the scan-area command."""
    with SolarAnalyzer(api_key=args.api_key) as analyzer:
        print(f"\nScanning area...")
        print(f"Radius: {args.radius}m, Grid spacing: {args.spacing}m")
        print(f"This may take several minutes depending on the area size.\n")

        if args.address:
            results = analyzer.scan_area(
                center_address=args.address,
                radius=args.radius,
                spacing=args.spacing,
                save_images=args.save_images
            )
        else:
            results = analyzer.scan_area(
                center_lat=args.latitude,
                center_lng=args.longitude,
                radius=args.radius,
                spacing=args.spacing,
                save_images=args.save_images
            )

        if results:
            without_solar = [r for r in results if not r['has_solar']]

            print(f"\n{'='*60}")
            print(f"Area Scan Complete")
            print(f"{'='*60}")
            print(f"Total properties analyzed: {len(results)}")
            print(f"Properties with solar: {len(results) - len(without_solar)}")
            print(f"Properties without solar: {len(without_solar)}")
            print(f"Solar adoption rate: {((len(results) - len(without_solar)) / len(results) * 100):.1f}%")
            print(f"{'='*60}\n")

            if without_solar:
                print(f"Found {len(without_solar)} properties without solar panels.")
                print("Run 'python -m solar_detection_app.cli export' to save the results.")
        else:
            print("Error: Area scan failed")
            sys.exit(1)


def export_command(args):
    """Handle the export command."""
    with SolarAnalyzer(api_key=args.api_key) as analyzer:
        output_path = Path(args.output) if args.output else None

        success = analyzer.export_results(
            format=args.format,
            output_path=output_path,
            without_solar_only=not args.all
        )

        if success:
            output_file = output_path or (
                CSV_OUTPUT_PATH if args.format == 'csv'
                else 'homes_without_solar.json'
            )
            print(f"\n✓ Results exported successfully to: {output_file}")

            # Show preview
            homes = analyzer.get_homes_without_solar() if not args.all else []
            if homes:
                print(f"\nFirst 5 addresses without solar panels:")
                for i, home in enumerate(homes[:5], 1):
                    print(f"{i}. {home['address']}")
        else:
            print("Error: Export failed")
            sys.exit(1)


def stats_command(args):
    """Handle the stats command."""
    with SolarAnalyzer(api_key=args.api_key) as analyzer:
        stats = analyzer.get_statistics()

        if stats:
            print(f"\n{'='*60}")
            print(f"Solar Panel Analysis Statistics")
            print(f"{'='*60}")
            print(f"Total properties analyzed: {stats['total_properties']}")
            print(f"Properties with solar: {stats['with_solar']}")
            print(f"Properties without solar: {stats['without_solar']}")
            print(f"Solar adoption rate: {stats['solar_adoption_rate']:.1f}%")
            print(f"Average detection confidence: {stats['average_confidence']:.2f}")
            print(f"{'='*60}\n")
        else:
            print("No analysis data available yet.")


def list_command(args):
    """Handle the list command."""
    with SolarAnalyzer(api_key=args.api_key) as analyzer:
        homes = analyzer.get_homes_without_solar()

        if homes:
            print(f"\n{'='*60}")
            print(f"Homes Without Solar Panels ({len(homes)} total)")
            print(f"{'='*60}\n")

            for i, home in enumerate(homes[:args.limit], 1):
                print(f"{i}. {home['address']}")
                print(f"   Coordinates: ({home['latitude']:.6f}, {home['longitude']:.6f})")
                print(f"   Confidence: {home['confidence']:.2%}")
                print(f"   Analyzed: {home['analysis_date']}")
                print()

            if len(homes) > args.limit:
                print(f"... and {len(homes) - args.limit} more")
                print(f"\nTo see all results, run: python -m solar_detection_app.cli export")
        else:
            print("No homes without solar panels found in database.")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Solar Panel Detection Application - Analyze properties for solar panels',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a single address
  python -m solar_detection_app.cli analyze-address "123 Main St, City, State"

  # Analyze coordinates
  python -m solar_detection_app.cli analyze-coordinates 37.7749 -122.4194

  # Scan an area around an address
  python -m solar_detection_app.cli scan-area --address "City Hall, San Francisco, CA" --radius 500

  # Export results to CSV
  python -m solar_detection_app.cli export --format csv

  # View statistics
  python -m solar_detection_app.cli stats
        """
    )

    parser.add_argument(
        '--api-key',
        help='Google Maps API key (or set GOOGLE_MAPS_API_KEY env variable)',
        default=GOOGLE_MAPS_API_KEY
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Analyze address command
    analyze_addr = subparsers.add_parser(
        'analyze-address',
        help='Analyze a single address for solar panels'
    )
    analyze_addr.add_argument('address', help='Street address to analyze')
    analyze_addr.add_argument(
        '--save-images',
        action='store_true',
        help='Save satellite images to disk'
    )

    # Analyze coordinates command
    analyze_coords = subparsers.add_parser(
        'analyze-coordinates',
        help='Analyze specific coordinates for solar panels'
    )
    analyze_coords.add_argument('latitude', type=float, help='Latitude')
    analyze_coords.add_argument('longitude', type=float, help='Longitude')
    analyze_coords.add_argument(
        '--save-images',
        action='store_true',
        help='Save satellite images to disk'
    )

    # Scan area command
    scan = subparsers.add_parser(
        'scan-area',
        help='Scan an area for properties and analyze them'
    )
    scan.add_argument(
        '--address',
        help='Center address for scanning'
    )
    scan.add_argument(
        '--latitude',
        type=float,
        help='Center latitude (if not using address)'
    )
    scan.add_argument(
        '--longitude',
        type=float,
        help='Center longitude (if not using address)'
    )
    scan.add_argument(
        '--radius',
        type=int,
        default=SCAN_RADIUS_METERS,
        help=f'Scan radius in meters (default: {SCAN_RADIUS_METERS})'
    )
    scan.add_argument(
        '--spacing',
        type=int,
        default=GRID_SPACING_METERS,
        help=f'Grid spacing in meters (default: {GRID_SPACING_METERS})'
    )
    scan.add_argument(
        '--save-images',
        action='store_true',
        help='Save satellite images to disk'
    )

    # Export command
    export = subparsers.add_parser(
        'export',
        help='Export analysis results to file'
    )
    export.add_argument(
        '--format',
        choices=['csv', 'json'],
        default='csv',
        help='Export format (default: csv)'
    )
    export.add_argument(
        '--output',
        help='Output file path'
    )
    export.add_argument(
        '--all',
        action='store_true',
        help='Export all properties (not just those without solar)'
    )

    # Statistics command
    subparsers.add_parser(
        'stats',
        help='Show analysis statistics'
    )

    # List command
    list_cmd = subparsers.add_parser(
        'list',
        help='List homes without solar panels'
    )
    list_cmd.add_argument(
        '--limit',
        type=int,
        default=20,
        help='Maximum number of results to display (default: 20)'
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Check for API key
    if not args.api_key:
        print("\nWarning: No Google Maps API key provided!")
        print("Set GOOGLE_MAPS_API_KEY environment variable or use --api-key option")
        print("Without an API key, the application cannot fetch satellite imagery.\n")

    # Route to appropriate command handler
    commands = {
        'analyze-address': analyze_address_command,
        'analyze-coordinates': analyze_coordinates_command,
        'scan-area': scan_area_command,
        'export': export_command,
        'stats': stats_command,
        'list': list_command
    }

    handler = commands.get(args.command)
    if handler:
        try:
            handler(args)
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            sys.exit(0)
        except Exception as e:
            logger.exception("Unexpected error occurred")
            print(f"\nError: {e}")
            sys.exit(1)


if __name__ == '__main__':
    main()
