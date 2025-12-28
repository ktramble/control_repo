"""
Basic Usage Examples for Solar Detection Application

This script demonstrates how to use the solar detection app programmatically
without using the CLI.
"""

import os
from solar_detection_app.analyzer import SolarAnalyzer
from solar_detection_app.config import GOOGLE_MAPS_API_KEY


def example_analyze_single_address():
    """Example: Analyze a single address."""
    print("\n" + "="*60)
    print("Example 1: Analyze a Single Address")
    print("="*60 + "\n")

    with SolarAnalyzer() as analyzer:
        result = analyzer.analyze_address("1 Infinite Loop, Cupertino, CA")

        if result:
            print(f"Address: {result['address']}")
            print(f"Has Solar: {result['has_solar']}")
            print(f"Confidence: {result['confidence']:.2%}")
            print(f"Panels Detected: {result['num_panels']}")


def example_analyze_coordinates():
    """Example: Analyze specific GPS coordinates."""
    print("\n" + "="*60)
    print("Example 2: Analyze Coordinates")
    print("="*60 + "\n")

    with SolarAnalyzer() as analyzer:
        # Coordinates for a known location
        result = analyzer.analyze_coordinates(37.7749, -122.4194)

        if result:
            print(f"Address: {result['address']}")
            print(f"Location: ({result['latitude']}, {result['longitude']})")
            print(f"Has Solar: {result['has_solar']}")
            print(f"Confidence: {result['confidence']:.2%}")


def example_scan_area():
    """Example: Scan an area for multiple properties."""
    print("\n" + "="*60)
    print("Example 3: Scan an Area")
    print("="*60 + "\n")

    with SolarAnalyzer() as analyzer:
        results = analyzer.scan_area(
            center_address="City Hall, San Francisco, CA",
            radius=100,  # 100 meters
            spacing=50,  # Check every 50 meters
            save_images=False
        )

        print(f"\nScanned {len(results)} locations")

        without_solar = [r for r in results if not r['has_solar']]
        print(f"Found {len(without_solar)} properties without solar panels")

        if without_solar:
            print("\nFirst 5 addresses without solar:")
            for i, prop in enumerate(without_solar[:5], 1):
                print(f"{i}. {prop['address']}")


def example_export_and_stats():
    """Example: Export results and view statistics."""
    print("\n" + "="*60)
    print("Example 4: Export Results and Statistics")
    print("="*60 + "\n")

    with SolarAnalyzer() as analyzer:
        # Get statistics
        stats = analyzer.get_statistics()
        print("Statistics:")
        print(f"  Total properties: {stats.get('total_properties', 0)}")
        print(f"  With solar: {stats.get('with_solar', 0)}")
        print(f"  Without solar: {stats.get('without_solar', 0)}")
        print(f"  Adoption rate: {stats.get('solar_adoption_rate', 0):.1f}%")

        # Export to CSV
        if stats.get('total_properties', 0) > 0:
            success = analyzer.export_results(format='csv')
            if success:
                print("\n✓ Results exported to CSV successfully")

        # Get homes without solar
        homes = analyzer.get_homes_without_solar()
        if homes:
            print(f"\nTotal homes without solar: {len(homes)}")


def example_batch_addresses():
    """Example: Analyze multiple addresses from a list."""
    print("\n" + "="*60)
    print("Example 5: Batch Process Multiple Addresses")
    print("="*60 + "\n")

    addresses = [
        "1600 Amphitheatre Parkway, Mountain View, CA",
        "1 Apple Park Way, Cupertino, CA",
        "500 Terry Francois Blvd, San Francisco, CA"
    ]

    with SolarAnalyzer() as analyzer:
        results = []

        for address in addresses:
            print(f"\nAnalyzing: {address}")
            result = analyzer.analyze_address(address)
            if result:
                results.append(result)
                status = "HAS SOLAR" if result['has_solar'] else "NO SOLAR"
                print(f"  Result: {status} (confidence: {result['confidence']:.2%})")

        print(f"\n\nProcessed {len(results)} addresses")
        without_solar = [r for r in results if not r['has_solar']]
        print(f"Addresses without solar: {len(without_solar)}")


def main():
    """Run all examples."""
    # Check for API key
    if not GOOGLE_MAPS_API_KEY:
        print("\n" + "="*60)
        print("WARNING: No Google Maps API key found!")
        print("="*60)
        print("\nPlease set GOOGLE_MAPS_API_KEY environment variable:")
        print("  export GOOGLE_MAPS_API_KEY='your-key-here'")
        print("\nOr pass it when creating SolarAnalyzer:")
        print("  analyzer = SolarAnalyzer(api_key='your-key-here')")
        print("\n" + "="*60 + "\n")
        return

    print("\n" + "="*60)
    print("Solar Detection Application - Usage Examples")
    print("="*60)

    # Run examples
    try:
        example_analyze_single_address()
        # example_analyze_coordinates()
        # example_scan_area()
        # example_export_and_stats()
        # example_batch_addresses()

        print("\n" + "="*60)
        print("Examples completed!")
        print("="*60 + "\n")
        print("Uncomment other examples in the script to try them out.")

    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user.")
    except Exception as e:
        print(f"\n\nError running examples: {e}")


if __name__ == "__main__":
    main()
