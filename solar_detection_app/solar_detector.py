"""
Solar Panel Detection Module

Uses computer vision and machine learning to detect solar panels on rooftops
from aerial/satellite imagery.
"""

import cv2
import numpy as np
from typing import Tuple, List, Dict
import logging

logger = logging.getLogger(__name__)


class SolarPanelDetector:
    """Detects solar panels in aerial imagery using computer vision."""

    def __init__(self, confidence_threshold: float = 0.7):
        """
        Initialize the solar panel detector.

        Args:
            confidence_threshold: Minimum confidence score for detection (0-1)
        """
        self.confidence_threshold = confidence_threshold
        self.model = None
        self._initialize_detector()

    def _initialize_detector(self):
        """Initialize the detection model."""
        # This can be extended to load a pre-trained model (YOLO, ResNet, etc.)
        # For now, we'll use traditional CV techniques
        logger.info("Initializing solar panel detector")

    def detect_solar_panels(self, image: np.ndarray) -> Dict:
        """
        Detect solar panels in an image.

        Args:
            image: Input image as numpy array (BGR format from OpenCV)

        Returns:
            Dictionary containing detection results:
            {
                'has_solar': bool,
                'confidence': float,
                'num_panels': int,
                'bounding_boxes': List[Tuple[int, int, int, int]]
            }
        """
        if image is None or image.size == 0:
            logger.warning("Invalid image provided")
            return self._empty_result()

        try:
            # Use multiple detection methods
            cv_result = self._cv_based_detection(image)
            color_result = self._color_based_detection(image)
            edge_result = self._edge_based_detection(image)

            # Combine results with weighted voting
            combined_confidence = (
                cv_result['confidence'] * 0.4 +
                color_result['confidence'] * 0.3 +
                edge_result['confidence'] * 0.3
            )

            has_solar = combined_confidence >= self.confidence_threshold

            # Merge bounding boxes
            all_boxes = (cv_result.get('bounding_boxes', []) +
                        color_result.get('bounding_boxes', []))
            merged_boxes = self._merge_overlapping_boxes(all_boxes)

            return {
                'has_solar': has_solar,
                'confidence': float(combined_confidence),
                'num_panels': len(merged_boxes),
                'bounding_boxes': merged_boxes,
                'method_scores': {
                    'cv_based': cv_result['confidence'],
                    'color_based': color_result['confidence'],
                    'edge_based': edge_result['confidence']
                }
            }

        except Exception as e:
            logger.error(f"Error during detection: {e}")
            return self._empty_result()

    def _cv_based_detection(self, image: np.ndarray) -> Dict:
        """
        Traditional computer vision based detection.
        Looks for rectangular patterns and consistent textures.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply adaptive thresholding
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )

        # Find contours
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        solar_candidates = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 100:  # Too small to be a solar panel
                continue

            # Approximate the contour to a polygon
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Solar panels are typically rectangular (4 vertices)
            if len(approx) >= 4:
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h if h > 0 else 0

                # Solar panels typically have aspect ratios between 0.5 and 2.5
                if 0.5 <= aspect_ratio <= 2.5:
                    solar_candidates.append((x, y, w, h))

        confidence = min(len(solar_candidates) / 5.0, 1.0) if solar_candidates else 0.0

        return {
            'confidence': confidence,
            'bounding_boxes': solar_candidates
        }

    def _color_based_detection(self, image: np.ndarray) -> Dict:
        """
        Color-based detection for solar panels.
        Solar panels typically appear dark blue/black in satellite imagery.
        """
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Define color range for solar panels (dark blue to black)
        lower_blue = np.array([90, 50, 20])
        upper_blue = np.array([130, 255, 100])

        lower_black = np.array([0, 0, 0])
        upper_black = np.array([180, 255, 50])

        # Create masks
        mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)
        mask_black = cv2.inRange(hsv, lower_black, upper_black)
        mask = cv2.bitwise_or(mask_blue, mask_black)

        # Apply morphological operations to remove noise
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        # Calculate the percentage of image with solar panel colors
        solar_pixel_ratio = np.sum(mask > 0) / (image.shape[0] * image.shape[1])

        # Find contours in the mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        bounding_boxes = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 200:  # Minimum area for solar panel
                x, y, w, h = cv2.boundingRect(contour)
                bounding_boxes.append((x, y, w, h))

        confidence = min(solar_pixel_ratio * 10, 1.0)

        return {
            'confidence': confidence,
            'bounding_boxes': bounding_boxes
        }

    def _edge_based_detection(self, image: np.ndarray) -> Dict:
        """
        Edge-based detection for regular patterns typical of solar panel arrays.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)

        # Detect edges using Canny
        edges = cv2.Canny(blurred, 50, 150)

        # Use Hough Line Transform to detect straight lines (common in solar arrays)
        lines = cv2.HoughLinesP(
            edges, 1, np.pi/180, threshold=50,
            minLineLength=30, maxLineGap=10
        )

        if lines is not None:
            # Analyze line patterns
            horizontal_lines = 0
            vertical_lines = 0

            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = np.abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)

                if angle < 10 or angle > 170:
                    horizontal_lines += 1
                elif 80 < angle < 100:
                    vertical_lines += 1

            # Solar panels typically have both horizontal and vertical lines
            total_grid_lines = min(horizontal_lines, vertical_lines)
            confidence = min(total_grid_lines / 20.0, 1.0)
        else:
            confidence = 0.0

        return {'confidence': confidence}

    def _merge_overlapping_boxes(
        self, boxes: List[Tuple[int, int, int, int]]
    ) -> List[Tuple[int, int, int, int]]:
        """Merge overlapping bounding boxes."""
        if not boxes:
            return []

        # Simple non-maximum suppression
        boxes = sorted(boxes, key=lambda x: x[2] * x[3], reverse=True)
        merged = []

        while boxes:
            current = boxes.pop(0)
            merged.append(current)

            # Remove boxes that overlap significantly with current
            boxes = [
                box for box in boxes
                if self._iou(current, box) < 0.5
            ]

        return merged

    @staticmethod
    def _iou(box1: Tuple[int, int, int, int],
             box2: Tuple[int, int, int, int]) -> float:
        """Calculate Intersection over Union for two bounding boxes."""
        x1, y1, w1, h1 = box1
        x2, y2, w2, h2 = box2

        # Calculate intersection
        x_left = max(x1, x2)
        y_top = max(y1, y2)
        x_right = min(x1 + w1, x2 + w2)
        y_bottom = min(y1 + h1, y2 + h2)

        if x_right < x_left or y_bottom < y_top:
            return 0.0

        intersection_area = (x_right - x_left) * (y_bottom - y_top)

        # Calculate union
        box1_area = w1 * h1
        box2_area = w2 * h2
        union_area = box1_area + box2_area - intersection_area

        return intersection_area / union_area if union_area > 0 else 0.0

    @staticmethod
    def _empty_result() -> Dict:
        """Return an empty detection result."""
        return {
            'has_solar': False,
            'confidence': 0.0,
            'num_panels': 0,
            'bounding_boxes': []
        }
