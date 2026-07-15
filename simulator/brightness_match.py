"""
brightness_match.py

Brightness verification module for the Daylight SWIR Star Tracker.

This module compares the observed brightness ordering with the
expected catalog magnitude ordering.

Pipeline

Detected Stars
      │
Integrated Brightness
      │
Catalog Magnitude
      │
Brightness Consistency
      │
Brightness Score
"""

import numpy as np


# ------------------------------------------------------------
# Magnitude -> Relative Brightness
# ------------------------------------------------------------

def magnitude_to_relative_brightness(magnitude):
    """
    Convert catalog magnitude into relative brightness.

    Smaller magnitude = brighter star.
    """

    return 10.0 ** (-0.4 * magnitude)


# ------------------------------------------------------------
# Normalize values
# ------------------------------------------------------------

def normalize(values):

    values = np.asarray(values, dtype=np.float64)

    if len(values) == 0:
        return values

    mn = values.min()
    mx = values.max()

    if mx - mn < 1e-12:
        return np.ones_like(values)

    return (values - mn) / (mx - mn)


# ------------------------------------------------------------
# Brightness score
# ------------------------------------------------------------

def brightness_score(observed, catalog_mag):
    """
    Compare measured brightness with catalog brightness.

    Parameters
    ----------
    observed : array
        Integrated detector brightness.

    catalog_mag : array
        Catalog magnitudes.

    Returns
    -------
    score : float
        Between 0 and 1.
    """

    observed = np.asarray(observed, dtype=np.float64)

    catalog = magnitude_to_relative_brightness(catalog_mag)

    observed = normalize(observed)

    catalog = normalize(catalog)

    error = np.mean(np.abs(observed - catalog))

    score = 1.0 - error

    score = np.clip(score, 0.0, 1.0)

    return float(score)


# ------------------------------------------------------------
# Rank comparison
# ------------------------------------------------------------

def rank_consistency(observed, catalog_mag):
    """
    Compare ordering only.

    Returns
    -------
    float
    """

    observed_order = np.argsort(-np.asarray(observed))

    catalog_order = np.argsort(
        magnitude_to_relative_brightness(catalog_mag)
    )[::-1]

    correct = np.sum(observed_order == catalog_order)

    return correct / len(observed_order)


# ------------------------------------------------------------
# Combined score
# ------------------------------------------------------------

def verify_brightness(observed, catalog_mag):

    score1 = brightness_score(
        observed,
        catalog_mag,
    )

    score2 = rank_consistency(
        observed,
        catalog_mag,
    )

    final_score = 0.5 * score1 + 0.5 * score2

    return {
        "brightness_score": score1,
        "rank_score": score2,
        "final_score": final_score,
    }


# ------------------------------------------------------------
# Self Test
# ------------------------------------------------------------

if __name__ == "__main__":

    observed = np.array([
        420000,
        310000,
        180000,
        120000,
        70000,
    ])

    catalog_mag = np.array([
        0.2,
        0.9,
        1.8,
        2.7,
        3.8,
    ])

    result = verify_brightness(
        observed,
        catalog_mag,
    )

    print("=" * 60)
    print("BRIGHTNESS MATCH TEST")
    print("=" * 60)

    print(f"Brightness Score : {result['brightness_score']:.3f}")
    print(f"Rank Score       : {result['rank_score']:.3f}")
    print(f"Final Score      : {result['final_score']:.3f}")