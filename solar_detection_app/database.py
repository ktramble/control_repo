"""
Database Module for Solar Detection Results

Handles storage and retrieval of analysis results in SQLite database
and exports to various formats (CSV, JSON).
"""

import sqlite3
import csv
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import logging

from .config import DATABASE_PATH, CSV_OUTPUT_PATH, OUTPUT_DIR

logger = logging.getLogger(__name__)


class SolarDatabase:
    """Manages storage of solar panel detection results."""

    def __init__(self, db_path: Path = DATABASE_PATH):
        """
        Initialize database connection.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn = None
        self._initialize_database()

    def _initialize_database(self):
        """Create database tables if they don't exist."""
        try:
            self.conn = sqlite3.connect(str(self.db_path))
            self.conn.row_factory = sqlite3.Row

            cursor = self.conn.cursor()

            # Create properties table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS properties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    address TEXT NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    has_solar BOOLEAN NOT NULL,
                    confidence REAL,
                    num_panels INTEGER,
                    analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    image_path TEXT,
                    notes TEXT,
                    UNIQUE(latitude, longitude)
                )
            ''')

            # Create index for faster queries
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_has_solar
                ON properties(has_solar)
            ''')

            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_address
                ON properties(address)
            ''')

            self.conn.commit()
            logger.info(f"Database initialized at {self.db_path}")

        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {e}")
            raise

    def add_property(
        self,
        address: str,
        latitude: float,
        longitude: float,
        has_solar: bool,
        confidence: float = 0.0,
        num_panels: int = 0,
        image_path: str = None,
        notes: str = None
    ) -> Optional[int]:
        """
        Add a property to the database.

        Args:
            address: Property street address
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            has_solar: Whether solar panels were detected
            confidence: Detection confidence score
            num_panels: Number of panels detected
            image_path: Path to saved satellite image
            notes: Additional notes

        Returns:
            Property ID if successful, None otherwise
        """
        try:
            cursor = self.conn.cursor()

            cursor.execute('''
                INSERT OR REPLACE INTO properties
                (address, latitude, longitude, has_solar, confidence,
                 num_panels, image_path, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                address, latitude, longitude, has_solar, confidence,
                num_panels, image_path, notes
            ))

            self.conn.commit()
            property_id = cursor.lastrowid

            logger.debug(f"Added property: {address} (ID: {property_id})")
            return property_id

        except sqlite3.Error as e:
            logger.error(f"Error adding property: {e}")
            return None

    def get_properties_without_solar(self) -> List[Dict]:
        """
        Retrieve all properties without solar panels.

        Returns:
            List of dictionaries containing property information
        """
        try:
            cursor = self.conn.cursor()

            cursor.execute('''
                SELECT * FROM properties
                WHERE has_solar = 0
                ORDER BY confidence DESC, address
            ''')

            properties = []
            for row in cursor.fetchall():
                properties.append(dict(row))

            logger.info(f"Retrieved {len(properties)} properties without solar")
            return properties

        except sqlite3.Error as e:
            logger.error(f"Error retrieving properties: {e}")
            return []

    def get_all_properties(self) -> List[Dict]:
        """Retrieve all analyzed properties."""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT * FROM properties ORDER BY analysis_date DESC')

            properties = []
            for row in cursor.fetchall():
                properties.append(dict(row))

            return properties

        except sqlite3.Error as e:
            logger.error(f"Error retrieving all properties: {e}")
            return []

    def get_statistics(self) -> Dict:
        """
        Get statistics about analyzed properties.

        Returns:
            Dictionary with analysis statistics
        """
        try:
            cursor = self.conn.cursor()

            # Total properties
            cursor.execute('SELECT COUNT(*) FROM properties')
            total = cursor.fetchone()[0]

            # Properties with solar
            cursor.execute('SELECT COUNT(*) FROM properties WHERE has_solar = 1')
            with_solar = cursor.fetchone()[0]

            # Properties without solar
            without_solar = total - with_solar

            # Average confidence
            cursor.execute('SELECT AVG(confidence) FROM properties')
            avg_confidence = cursor.fetchone()[0] or 0.0

            return {
                'total_properties': total,
                'with_solar': with_solar,
                'without_solar': without_solar,
                'solar_adoption_rate': (with_solar / total * 100) if total > 0 else 0.0,
                'average_confidence': round(avg_confidence, 2)
            }

        except sqlite3.Error as e:
            logger.error(f"Error calculating statistics: {e}")
            return {}

    def export_to_csv(
        self,
        output_path: Path = CSV_OUTPUT_PATH,
        without_solar_only: bool = True
    ) -> bool:
        """
        Export property data to CSV file.

        Args:
            output_path: Path for CSV output file
            without_solar_only: Only export properties without solar panels

        Returns:
            True if successful, False otherwise
        """
        try:
            if without_solar_only:
                properties = self.get_properties_without_solar()
            else:
                properties = self.get_all_properties()

            if not properties:
                logger.warning("No properties to export")
                return False

            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'address', 'latitude', 'longitude', 'has_solar',
                    'confidence', 'num_panels', 'analysis_date'
                ]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for prop in properties:
                    writer.writerow({
                        'address': prop['address'],
                        'latitude': prop['latitude'],
                        'longitude': prop['longitude'],
                        'has_solar': prop['has_solar'],
                        'confidence': prop['confidence'],
                        'num_panels': prop['num_panels'],
                        'analysis_date': prop['analysis_date']
                    })

            logger.info(f"Exported {len(properties)} properties to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return False

    def export_to_json(
        self,
        output_path: Path = None,
        without_solar_only: bool = True
    ) -> bool:
        """
        Export property data to JSON file.

        Args:
            output_path: Path for JSON output file
            without_solar_only: Only export properties without solar panels

        Returns:
            True if successful, False otherwise
        """
        if output_path is None:
            output_path = OUTPUT_DIR / 'homes_without_solar.json'

        try:
            if without_solar_only:
                properties = self.get_properties_without_solar()
            else:
                properties = self.get_all_properties()

            if not properties:
                logger.warning("No properties to export")
                return False

            with open(output_path, 'w', encoding='utf-8') as jsonfile:
                json.dump(properties, jsonfile, indent=2, default=str)

            logger.info(f"Exported {len(properties)} properties to {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
            return False

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.debug("Database connection closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
