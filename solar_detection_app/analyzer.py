"""
Main Solar Panel Analysis Engine

Coordinates the detection, geocoding, and data storage processes.
"""

import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import time

from .solar_detector import SolarPanelDetector
from .maps_integration import GoogleMapsClient
from .database import SolarDatabase
from .config import (
    SOLAR_PANEL_CONFIDENCE_THRESHOLD,
    SCAN_RADIUS_METERS,
    GRID_SPACING_METERS,
    DATA_DIR
)

logger = logging.getLogger(__name__)


class SolarAnalyzer:
    """Main application class for analyzing properties for solar panels."""

    def __init__(
        self,
        api_key: str = None,
        confidence_threshold: float = SOLAR_PANEL_CONFIDENCE_THRESHOLD
    ):
        """
        Initialize the solar analyzer.

        Args:
            api_key: Google Maps API key
            confidence_threshold: Minimum confidence for solar detection
        """
        self.detector = SolarPanelDetector(confidence_threshold)
        self.maps_client = GoogleMapsClient(api_key)
        self.database = SolarDatabase()

        logger.info("Solar Analyzer initialized")

    def analyze_address(
        self,
        address: str,
        save_image: bool = False
    ) -> Optional[Dict]:
        """
        Analyze a single address for solar panels.

        Args:
            address: Street address to analyze
            save_image: Whether to save the satellite image

        Returns:
            Dictionary with analysis results or None if failed
        """
        logger.info(f"Analyzing address: {address}")

        # Geocode the address
        geocode_result = self.maps_client.geocode_address(address)
        if not geocode_result:
            logger.warning(f"Could not geocode address: {address}")
            return None

        lat = geocode_result['lat']
        lng = geocode_result['lng']
        formatted_address = geocode_result['formatted_address']

        # Get satellite image
        image = self.maps_client.get_satellite_image(lat, lng)
        if image is None:
            logger.warning(f"Could not retrieve image for: {address}")
            return None

        # Detect solar panels
        detection_result = self.detector.detect_solar_panels(image)

        # Save image if requested
        image_path = None
        if save_image:
            timestamp = int(time.time())
            filename = f"{lat}_{lng}_{timestamp}.jpg"
            image_path = DATA_DIR / filename
            self.maps_client.save_image(image, image_path)

        # Store in database
        self.database.add_property(
            address=formatted_address,
            latitude=lat,
            longitude=lng,
            has_solar=detection_result['has_solar'],
            confidence=detection_result['confidence'],
            num_panels=detection_result['num_panels'],
            image_path=str(image_path) if image_path else None
        )

        result = {
            'address': formatted_address,
            'latitude': lat,
            'longitude': lng,
            'has_solar': detection_result['has_solar'],
            'confidence': detection_result['confidence'],
            'num_panels': detection_result['num_panels']
        }

        logger.info(
            f"Analysis complete: {formatted_address} - "
            f"Solar: {detection_result['has_solar']} "
            f"(confidence: {detection_result['confidence']:.2f})"
        )

        return result

    def analyze_coordinates(
        self,
        latitude: float,
        longitude: float,
        save_image: bool = False
    ) -> Optional[Dict]:
        """
        Analyze a specific geographic coordinate.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            save_image: Whether to save the satellite image

        Returns:
            Dictionary with analysis results or None if failed
        """
        logger.info(f"Analyzing coordinates: ({latitude}, {longitude})")

        # Get address for coordinates
        address = self.maps_client.reverse_geocode(latitude, longitude)
        if not address:
            address = f"Unknown ({latitude:.6f}, {longitude:.6f})"
            logger.warning(f"Could not reverse geocode: ({latitude}, {longitude})")

        # Get satellite image
        image = self.maps_client.get_satellite_image(latitude, longitude)
        if image is None:
            logger.warning(f"Could not retrieve image for: ({latitude}, {longitude})")
            return None

        # Detect solar panels
        detection_result = self.detector.detect_solar_panels(image)

        # Save image if requested
        image_path = None
        if save_image:
            timestamp = int(time.time())
            filename = f"{latitude}_{longitude}_{timestamp}.jpg"
            image_path = DATA_DIR / filename
            self.maps_client.save_image(image, image_path)

        # Store in database
        self.database.add_property(
            address=address,
            latitude=latitude,
            longitude=longitude,
            has_solar=detection_result['has_solar'],
            confidence=detection_result['confidence'],
            num_panels=detection_result['num_panels'],
            image_path=str(image_path) if image_path else None
        )

        result = {
            'address': address,
            'latitude': latitude,
            'longitude': longitude,
            'has_solar': detection_result['has_solar'],
            'confidence': detection_result['confidence'],
            'num_panels': detection_result['num_panels']
        }

        logger.info(
            f"Analysis complete: ({latitude}, {longitude}) - "
            f"Solar: {detection_result['has_solar']} "
            f"(confidence: {detection_result['confidence']:.2f})"
        )

        return result

    def scan_area(
        self,
        center_address: str = None,
        center_lat: float = None,
        center_lng: float = None,
        radius: int = SCAN_RADIUS_METERS,
        spacing: int = GRID_SPACING_METERS,
        save_images: bool = False
    ) -> List[Dict]:
        """
        Scan an area for properties and analyze them for solar panels.

        Args:
            center_address: Center address for scanning
            center_lat: Center latitude (if address not provided)
            center_lng: Center longitude (if address not provided)
            radius: Scan radius in meters
            spacing: Distance between scan points in meters
            save_images: Whether to save satellite images

        Returns:
            List of analysis results
        """
        # Determine center coordinates
        if center_address:
            geocode_result = self.maps_client.geocode_address(center_address)
            if not geocode_result:
                logger.error(f"Could not geocode center address: {center_address}")
                return []
            center_lat = geocode_result['lat']
            center_lng = geocode_result['lng']
        elif center_lat is None or center_lng is None:
            logger.error("Must provide either center address or coordinates")
            return []

        logger.info(
            f"Scanning area centered at ({center_lat}, {center_lng}) "
            f"with radius {radius}m"
        )

        # Generate grid of coordinates
        coordinates = self.maps_client.generate_grid_coordinates(
            center_lat, center_lng, radius, spacing
        )

        results = []
        total = len(coordinates)

        for idx, (lat, lng) in enumerate(coordinates, 1):
            logger.info(f"Processing point {idx}/{total}")

            result = self.analyze_coordinates(lat, lng, save_image=save_images)
            if result:
                results.append(result)

            # Small delay to avoid overwhelming the API
            time.sleep(0.2)

        logger.info(f"Area scan complete: {len(results)} properties analyzed")
        return results

    def get_homes_without_solar(self) -> List[Dict]:
        """
        Retrieve all analyzed homes that don't have solar panels.

        Returns:
            List of properties without solar panels
        """
        return self.database.get_properties_without_solar()

    def export_results(
        self,
        format: str = 'csv',
        output_path: Path = None,
        without_solar_only: bool = True
    ) -> bool:
        """
        Export analysis results to file.

        Args:
            format: Export format ('csv' or 'json')
            output_path: Output file path
            without_solar_only: Only export homes without solar

        Returns:
            True if successful, False otherwise
        """
        if format.lower() == 'csv':
            return self.database.export_to_csv(output_path, without_solar_only)
        elif format.lower() == 'json':
            return self.database.export_to_json(output_path, without_solar_only)
        else:
            logger.error(f"Unsupported export format: {format}")
            return False

    def get_statistics(self) -> Dict:
        """Get analysis statistics."""
        return self.database.get_statistics()

    def close(self):
        """Clean up resources."""
        self.database.close()
        logger.info("Solar Analyzer closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
