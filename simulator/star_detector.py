"""
star_detector.py

Brightness-based Daylight Star Detection

Pipeline

Detector Image
      │
Median Background
      │
Threshold
      │
Connected Components
      │
Centroid
      │
Detected Stars
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt

from simulator.camera import Camera
from simulator.projection import project_catalog
from simulator.optics import render_optics
from simulator.atmosphere import apply_atmosphere
from simulator.detector import SWIRDetector


# ------------------------------------------------------------
# Detector
# ------------------------------------------------------------

def detect_stars(
    image,
    threshold_sigma=5,
    min_area=3,
):
    """
    Detect stars using adaptive brightness threshold.
    """

    image = image.astype(np.float32)

    median = np.median(image)

    std = np.std(image)

    threshold = median + threshold_sigma * std

    binary = (image > threshold).astype(np.uint8)

    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)

    stars = []

    for i in range(1, num_labels):

        area = stats[i, cv2.CC_STAT_AREA]

        if area < min_area:
            continue

        x, y = centroids[i]

        brightness = image[labels == i].sum()

        stars.append({

            "x": x,

            "y": y,

            "brightness": brightness,

            "area": area

        })

    return stars, binary


# ------------------------------------------------------------
# Test
# ------------------------------------------------------------

if __name__ == "__main__":

    cam = Camera()

    print("="*60)
    print("DAYLIGHT STAR DETECTOR")
    print("="*60)

    visible = project_catalog(cam)

    optical = render_optics(
        visible,
        cam,
    )

    atmosphere = apply_atmosphere(optical)

    detector = SWIRDetector()

    detector_image = detector.capture(atmosphere)

    stars, binary = detect_stars(detector_image)

    print()

    print("Detected Stars :", len(stars))

    plt.figure(figsize=(8,8))

    plt.imshow(detector_image,
               cmap="gray",
               origin="lower")

    for s in stars:

        plt.plot(
            s["x"],
            s["y"],
            "ro",
            markersize=5,
        )

    plt.title("Detected Daylight Stars")

    plt.show()