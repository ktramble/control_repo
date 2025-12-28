"""
Google Maps Integration Module

Handles interaction with Google Maps APIs for imagery retrieval,
geocoding, and address extraction.
"""

import requests
import io
import cv2
import numpy as np
from typing import Tuple, List, Dict, Optional
import logging
import time
from pathlib import Path

from .config import (
    GOOGLE_MAPS_API_KEY,
    MAPS_ZOOM_LEVEL,
    SATELLITE_VIEW,
    IMAGE_SIZE
)

logger = logging.getLogger(__name__)


class GoogleMapsClient:
    """Client for interacting with Google Maps APIs."""

    def __init__(self, api_key: str = None):
        """
        Initialize Google Maps client.

        Args:
            api_key: Google Maps API key (if not provided, uses config)
        """
        self.api_key = api_key or GOOGLE_MAPS_API_KEY
        if not self.api_key:
            logger.warning(
                "No Google Maps API key provided. "
                "Set GOOGLE_MAPS_API_KEY environment variable."
            )

        self.static_maps_url = "https://maps.googleapis.com/maps/api/staticmap"
        self.geocoding_url = "https://maps.googleapis.com/maps/api/geocode/json"
        self.places_url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

        # Rate limiting
        self.request_delay = 0.1  # Seconds between requests
        self.last_request_time = 0

    def _rate_limit(self):
        """Implement rate limiting for API requests."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.request_delay:
            time.sleep(self.request_delay - time_since_last)
        self.last_request_time = time.time()

    def get_satellite_image(
        self,
        latitude: float,
        longitude: float,
        zoom: int = MAPS_ZOOM_LEVEL,
        size: Tuple[int, int] = IMAGE_SIZE
    ) -> Optional[np.ndarray]:
        """
        Retrieve satellite imagery for a given location.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            zoom: Zoom level (1-21, higher = more detail)
            size: Image size as (width, height)

        Returns:
            Image as numpy array (BGR format) or None if failed
        """
        if not self.api_key:
            logger.error("API key required for satellite imagery")
            return None

        self._rate_limit()

        params = {
            'center': f'{latitude},{longitude}',
            'zoom': zoom,
            'size': f'{size[0]}x{size[1]}',
            'maptype': 'satellite',
            'key': self.api_key
        }

        try:
            response = requests.get(self.static_maps_url, params=params, timeout=10)
            response.raise_for_status()

            # Convert response to image
            image_data = np.frombuffer(response.content, dtype=np.uint8)
            image = cv2.imdecode(image_data, cv2.IMREAD_COLOR)

            if image is None:
                logger.error("Failed to decode image")
                return None

            logger.debug(f"Retrieved satellite image for ({latitude}, {longitude})")
            return image

        except requests.RequestException as e:
            logger.error(f"Failed to retrieve satellite image: {e}")
            return None

    def geocode_address(self, address: str) -> Optional[Dict]:
        """
        Convert an address to geographic coordinates.

        Args:
            address: Street address to geocode

        Returns:
            Dictionary with 'lat', 'lng', and 'formatted_address' or None
        """
        if not self.api_key:
            logger.error("API key required for geocoding")
            return None

        self._rate_limit()

        params = {
            'address': address,
            'key': self.api_key
        }

        try:
            response = requests.get(self.geocoding_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data['status'] == 'OK' and data['results']:
                result = data['results'][0]
                location = result['geometry']['location']

                return {
                    'lat': location['lat'],
                    'lng': location['lng'],
                    'formatted_address': result['formatted_address'],
                    'place_id': result.get('place_id', ''),
                    'types': result.get('types', [])
                }
            else:
                logger.warning(f"Geocoding failed: {data['status']}")
                return None

        except requests.RequestException as e:
            logger.error(f"Geocoding request failed: {e}")
            return None

    def reverse_geocode(
        self,
        latitude: float,
        longitude: float
    ) -> Optional[str]:
        """
        Convert geographic coordinates to a street address.

        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate

        Returns:
            Formatted street address or None
        """
        if not self.api_key:
            logger.error("API key required for reverse geocoding")
            return None

        self._rate_limit()

        params = {
            'latlng': f'{latitude},{longitude}',
            'key': self.api_key,
            'result_type': 'street_address'
        }

        try:
            response = requests.get(self.geocoding_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data['status'] == 'OK' and data['results']:
                # Return the first street address result
                for result in data['results']:
                    if 'street_address' in result['types']:
                        return result['formatted_address']

                # If no exact street address, return the first result
                return data['results'][0]['formatted_address']
            else:
                logger.warning(
                    f"Reverse geocoding failed for ({latitude}, {longitude}): "
                    f"{data['status']}"
                )
                return None

        except requests.RequestException as e:
            logger.error(f"Reverse geocoding request failed: {e}")
            return None

    def find_nearby_addresses(
        self,
        latitude: float,
        longitude: float,
        radius: int = 100
    ) -> List[Dict]:
        """
        Find nearby addresses around a geographic point.

        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius: Search radius in meters

        Returns:
            List of dictionaries containing address information
        """
        if not self.api_key:
            logger.error("API key required for nearby search")
            return []

        self._rate_limit()

        # Use Places API to find nearby places
        params = {
            'location': f'{latitude},{longitude}',
            'radius': radius,
            'type': 'premise',  # Buildings/addresses
            'key': self.api_key
        }

        try:
            response = requests.get(self.places_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            addresses = []
            if data['status'] == 'OK':
                for place in data.get('results', []):
                    location = place['geometry']['location']
                    addresses.append({
                        'name': place.get('name', ''),
                        'vicinity': place.get('vicinity', ''),
                        'lat': location['lat'],
                        'lng': location['lng'],
                        'place_id': place.get('place_id', '')
                    })

            logger.debug(f"Found {len(addresses)} nearby addresses")
            return addresses

        except requests.RequestException as e:
            logger.error(f"Nearby search failed: {e}")
            return []

    def generate_grid_coordinates(
        self,
        center_lat: float,
        center_lng: float,
        radius_meters: int,
        spacing_meters: int
    ) -> List[Tuple[float, float]]:
        """
        Generate a grid of coordinates around a center point.

        Args:
            center_lat: Center latitude
            center_lng: Center longitude
            radius_meters: Radius of area to cover
            spacing_meters: Distance between grid points

        Returns:
            List of (latitude, longitude) tuples
        """
        # Approximate conversion (1 degree ≈ 111,320 meters at equator)
        lat_offset_per_meter = 1 / 111320
        lng_offset_per_meter = 1 / (111320 * np.cos(np.radians(center_lat)))

        coordinates = []
        steps = int(radius_meters / spacing_meters)

        for i in range(-steps, steps + 1):
            for j in range(-steps, steps + 1):
                lat_offset = i * spacing_meters * lat_offset_per_meter
                lng_offset = j * spacing_meters * lng_offset_per_meter

                lat = center_lat + lat_offset
                lng = center_lng + lng_offset

                # Check if point is within radius
                distance = self._haversine_distance(
                    center_lat, center_lng, lat, lng
                )
                if distance <= radius_meters:
                    coordinates.append((lat, lng))

        logger.info(
            f"Generated {len(coordinates)} grid points "
            f"with {spacing_meters}m spacing"
        )
        return coordinates

    @staticmethod
    def _haversine_distance(
        lat1: float, lon1: float,
        lat2: float, lon2: float
    ) -> float:
        """
        Calculate distance between two points in meters using Haversine formula.
        """
        R = 6371000  # Earth's radius in meters

        phi1 = np.radians(lat1)
        phi2 = np.radians(lat2)
        delta_phi = np.radians(lat2 - lat1)
        delta_lambda = np.radians(lon2 - lon1)

        a = (np.sin(delta_phi / 2) ** 2 +
             np.cos(phi1) * np.cos(phi2) * np.sin(delta_lambda / 2) ** 2)
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

        return R * c

    def save_image(self, image: np.ndarray, filepath: Path):
        """Save an image to disk."""
        try:
            cv2.imwrite(str(filepath), image)
            logger.debug(f"Saved image to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save image: {e}")
