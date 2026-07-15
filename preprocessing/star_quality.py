"""
star_quality.py

Daylight SWIR Star Quality Filter

Pipeline

Centroids
     │
Quality Filter
     │
Good Stars
     │
Unit Vectors
"""

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    STAR_QUALITY_WINDOW,
    STAR_QUALITY_MIN_SNR,
    STAR_QUALITY_MIN_ROUNDNESS,
    STAR_QUALITY_MIN_PIXELS,
    STAR_QUALITY_MAX_PIXELS,
)


# --------------------------------------------------------
# Blob circularity
# --------------------------------------------------------

def circularity(area, perimeter):
    """
    Circularity:
        1.0 = perfect circle
        <1 = elongated
    """
    if perimeter <= 0:
        return 0.0

    return (4.0 * np.pi * area) / (perimeter * perimeter)


# --------------------------------------------------------
# Estimate blob perimeter
# --------------------------------------------------------

def estimate_perimeter(mask):

    h, w = mask.shape
    p = 0

    for y in range(h):
        for x in range(w):

            if not mask[y, x]:
                continue

            neighbours = 0

            if y > 0 and mask[y - 1, x]:
                neighbours += 1

            if y < h - 1 and mask[y + 1, x]:
                neighbours += 1

            if x > 0 and mask[y, x - 1]:
                neighbours += 1

            if x < w - 1 and mask[y, x + 1]:
                neighbours += 1

            if neighbours < 4:
                p += 1

    return p


# --------------------------------------------------------
# Signal to Noise Ratio
# --------------------------------------------------------

def compute_snr(signal, background_std):

    if background_std <= 1e-6:
        return 0.0

    return signal / background_std


# --------------------------------------------------------
# Main Quality Filter
# --------------------------------------------------------

def filter_stars(
    image,
    centroids,
    window=STAR_QUALITY_WINDOW,
    min_snr=STAR_QUALITY_MIN_SNR,
    min_roundness=STAR_QUALITY_MIN_ROUNDNESS,
    min_pixels=STAR_QUALITY_MIN_PIXELS,
    max_pixels=STAR_QUALITY_MAX_PIXELS,
):
    """
    Adaptive Star Quality Filter

    Works for both:
        • simulated .npy images
        • real FITS images
    """

    if len(centroids) == 0:
        return centroids

    image = image.astype(np.float32)

    keep = []

    H, W = image.shape

    for star in centroids:

        x = int(round(star["x"]))
        y = int(round(star["y"]))

        x1 = max(0, x - window)
        x2 = min(W, x + window + 1)

        y1 = max(0, y - window)
        y2 = min(H, y + window + 1)

        roi = image[y1:y2, x1:x2]

        if roi.size == 0:
            continue

        background = np.median(roi)
        background_std = np.std(roi)

        signal = np.max(roi) - background

        # Avoid division by zero
        background_std = max(background_std, 1e-6)

        snr = signal / background_std

        area = max(1, int(star["npix"]))

        mask = roi > background

        perimeter = estimate_perimeter(mask)

        roundness = circularity(area, perimeter)

        # -------------------------------------------------
        # Adaptive thresholds
        # -------------------------------------------------

        # FITS images usually have lower SNR
        if snr < max(2.0, min_snr * 0.4):
            continue

        # Accept slightly smaller stars
        if area < max(1, min_pixels // 2):
            continue

        # Accept larger blobs
        if area > max_pixels * 3:
            continue

        # Allow elongated stars
        if roundness < max(0.15, min_roundness * 0.5):
            continue

        keep.append(star)

    if len(keep) == 0:
        print("WARNING: No stars passed quality filter.")
        print("Returning brightest detections instead.")

        centroids = np.sort(centroids, order="flux")[::-1]

        return centroids[:25]

    keep = np.array(keep, dtype=centroids.dtype)

    keep = keep[np.argsort(-keep["flux"])]

    return keep

# --------------------------------------------------------

if __name__ == "__main__":
    print("Star Quality Filter Loaded.")