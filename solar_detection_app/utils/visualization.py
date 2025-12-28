"""
Visualization utilities for solar detection results.

Provides functions to visualize detection results, draw bounding boxes,
and create analysis reports.
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple
from pathlib import Path


def draw_detection_results(
    image: np.ndarray,
    detection_result: Dict,
    output_path: Path = None
) -> np.ndarray:
    """
    Draw bounding boxes and detection information on image.

    Args:
        image: Input image as numpy array
        detection_result: Detection result dictionary from SolarPanelDetector
        output_path: Optional path to save annotated image

    Returns:
        Annotated image
    """
    annotated = image.copy()

    # Draw bounding boxes for detected panels
    for box in detection_result.get('bounding_boxes', []):
        x, y, w, h = box
        color = (0, 255, 0) if detection_result['has_solar'] else (0, 0, 255)
        cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)

    # Add text overlay
    has_solar = detection_result['has_solar']
    confidence = detection_result['confidence']
    num_panels = detection_result['num_panels']

    status_text = f"Solar: {'YES' if has_solar else 'NO'}"
    confidence_text = f"Confidence: {confidence:.2%}"
    panels_text = f"Panels: {num_panels}"

    # Text properties
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.7
    thickness = 2
    text_color = (255, 255, 255)
    bg_color = (0, 150, 0) if has_solar else (0, 0, 150)

    # Draw background rectangles for text
    texts = [status_text, confidence_text, panels_text]
    y_offset = 30

    for i, text in enumerate(texts):
        (text_width, text_height), baseline = cv2.getTextSize(
            text, font, font_scale, thickness
        )

        # Background rectangle
        cv2.rectangle(
            annotated,
            (10, y_offset + i * 35 - text_height - 5),
            (10 + text_width + 10, y_offset + i * 35 + baseline + 5),
            bg_color,
            -1
        )

        # Text
        cv2.putText(
            annotated,
            text,
            (15, y_offset + i * 35),
            font,
            font_scale,
            text_color,
            thickness
        )

    # Save if output path provided
    if output_path:
        cv2.imwrite(str(output_path), annotated)

    return annotated


def create_comparison_view(
    original: np.ndarray,
    annotated: np.ndarray
) -> np.ndarray:
    """
    Create side-by-side comparison of original and annotated images.

    Args:
        original: Original satellite image
        annotated: Annotated image with detection results

    Returns:
        Combined comparison image
    """
    # Ensure both images have the same height
    h1, w1 = original.shape[:2]
    h2, w2 = annotated.shape[:2]

    max_height = max(h1, h2)

    # Resize if needed
    if h1 != max_height:
        original = cv2.resize(original, (int(w1 * max_height / h1), max_height))
    if h2 != max_height:
        annotated = cv2.resize(annotated, (int(w2 * max_height / h2), max_height))

    # Add labels
    label_original = np.zeros((30, original.shape[1], 3), dtype=np.uint8)
    label_annotated = np.zeros((30, annotated.shape[1], 3), dtype=np.uint8)

    cv2.putText(
        label_original, "Original", (10, 20),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
    )
    cv2.putText(
        label_annotated, "Detection Results", (10, 20),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
    )

    # Stack labels with images
    original_with_label = np.vstack([label_original, original])
    annotated_with_label = np.vstack([label_annotated, annotated])

    # Combine side by side
    comparison = np.hstack([original_with_label, annotated_with_label])

    return comparison


def generate_html_report(
    results: List[Dict],
    output_path: Path,
    title: str = "Solar Panel Detection Report"
):
    """
    Generate an HTML report from detection results.

    Args:
        results: List of detection results
        output_path: Path for HTML file
        title: Report title
    """
    html_template = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }}
            h1 {{
                color: #333;
                border-bottom: 3px solid #4CAF50;
                padding-bottom: 10px;
            }}
            .summary {{
                background: white;
                padding: 20px;
                border-radius: 5px;
                margin-bottom: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            .property {{
                background: white;
                padding: 15px;
                margin: 10px 0;
                border-radius: 5px;
                border-left: 4px solid #ddd;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            .has-solar {{
                border-left-color: #4CAF50;
            }}
            .no-solar {{
                border-left-color: #f44336;
            }}
            .label {{
                font-weight: bold;
                color: #666;
            }}
            .value {{
                color: #333;
            }}
            .badge {{
                display: inline-block;
                padding: 5px 10px;
                border-radius: 3px;
                color: white;
                font-weight: bold;
                margin-left: 10px;
            }}
            .badge-yes {{
                background-color: #4CAF50;
            }}
            .badge-no {{
                background-color: #f44336;
            }}
        </style>
    </head>
    <body>
        <h1>{title}</h1>
        <div class="summary">
            <h2>Summary</h2>
            <p><span class="label">Total Properties:</span> <span class="value">{total}</span></p>
            <p><span class="label">With Solar:</span> <span class="value">{with_solar}</span></p>
            <p><span class="label">Without Solar:</span> <span class="value">{without_solar}</span></p>
            <p><span class="label">Adoption Rate:</span> <span class="value">{adoption_rate:.1f}%</span></p>
        </div>
        <h2>Properties</h2>
        {properties_html}
    </body>
    </html>
    """

    property_template = """
    <div class="property {class_name}">
        <h3>{address} <span class="badge {badge_class}">{status}</span></h3>
        <p><span class="label">Coordinates:</span> <span class="value">({lat:.6f}, {lng:.6f})</span></p>
        <p><span class="label">Confidence:</span> <span class="value">{confidence:.2%}</span></p>
        <p><span class="label">Panels Detected:</span> <span class="value">{num_panels}</span></p>
    </div>
    """

    # Calculate summary
    total = len(results)
    with_solar = sum(1 for r in results if r.get('has_solar', False))
    without_solar = total - with_solar
    adoption_rate = (with_solar / total * 100) if total > 0 else 0

    # Generate properties HTML
    properties_html = ""
    for result in results:
        has_solar = result.get('has_solar', False)
        properties_html += property_template.format(
            class_name='has-solar' if has_solar else 'no-solar',
            address=result.get('address', 'Unknown'),
            status='HAS SOLAR' if has_solar else 'NO SOLAR',
            badge_class='badge-yes' if has_solar else 'badge-no',
            lat=result.get('latitude', 0),
            lng=result.get('longitude', 0),
            confidence=result.get('confidence', 0),
            num_panels=result.get('num_panels', 0)
        )

    # Generate final HTML
    html = html_template.format(
        title=title,
        total=total,
        with_solar=with_solar,
        without_solar=without_solar,
        adoption_rate=adoption_rate,
        properties_html=properties_html
    )

    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
