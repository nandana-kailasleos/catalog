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
    Reject bad detections.

    Returns
    -------
    filtered_centroids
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

        background = np.median(roi)
        background_std = np.std(roi)

        signal = np.max(roi) - background

        snr = compute_snr(signal, background_std)

        area = star["npix"]

        mask = roi > background

        perimeter = estimate_perimeter(mask)

        roundness = circularity(area, perimeter)

        if snr < min_snr:
            continue

        if area < min_pixels:
            continue

        if area > max_pixels:
            continue

        if roundness < min_roundness:
            continue

        keep.append(star)

    if len(keep) == 0:
        return np.array([], dtype=centroids.dtype)

    keep = np.array(keep, dtype=centroids.dtype)
    keep = keep[np.argsort(-keep["flux"])]

    return keep


# --------------------------------------------------------

if __name__ == "__main__":
    print("Star Quality Filter Loaded.")