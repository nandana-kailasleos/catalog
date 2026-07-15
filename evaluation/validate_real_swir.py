"""
validate_real_swir.py

Validation of both

1. Synthetic images
2. Real SkyView FITS images
"""

import os
import sys

ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, ROOT)

# ----------------------------------------------------
# CHANGE THIS ONLY
# ----------------------------------------------------

IMAGE = "real_images/orion1.fits"

# IMAGE = "images/simulated_daylight_8bit.png"

# ----------------------------------------------------

from preprocessing.prepare_image import prepare_image

from preprocessing.detect_stars import (
    preprocess_image,
    detect_stars,
    print_stars,
    show_statistics,
    save_centroids,
    save_overlay
)

from preprocessing.centroid import extract_centroids

import numpy as np

print("=" * 60)
print("REAL SWIR VALIDATION")
print("=" * 60)

print("Loading :", IMAGE)

image = prepare_image(IMAGE)

print("Image Size :", image.shape)

extension = os.path.splitext(IMAGE)[1].lower()

# ======================================================
# SKYVIEW FITS
# ======================================================

if extension == ".fits":

    print("\nUsing centroid extraction...\n")

    centroids = extract_centroids(image)

    stars = []

    for c in centroids:

        stars.append({

            "x": float(c["x"]),

            "y": float(c["y"]),

            "flux": float(c["flux"]),

            "radius": 3

        })

# ======================================================
# SYNTHETIC PNG
# ======================================================

else:

    print("\nUsing blob detector...\n")

    processed = preprocess_image(image)

    stars = detect_stars(processed)

# ======================================================
# RESULTS
# ======================================================

print_stars(stars)

show_statistics(stars)

save_centroids(stars)

save_overlay(image, stars)

print()

print("=" * 60)
print("VALIDATION COMPLETE")
print("=" * 60)

print("Detected Stars :", len(stars))

if len(stars) > 0:

    brightest = stars[0]

    print()

    print("Brightest Star")

    print("----------------")

    print("X :", brightest["x"])

    print("Y :", brightest["y"])

    print("Flux :", brightest["flux"])

print()

print("Centroids saved")

print("Overlay saved")

print("=" * 60)