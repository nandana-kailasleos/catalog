"""
tests/test_brightness.py

TEST CASE 5

Brightness Verification

Expected:
Changing the observed brightness order (relative to catalog
magnitude order) should lower the brightness consistency score.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from simulator.brightness_match import brightness_score


def test_brightness_ordering():
    """
    Verify that incorrect brightness ordering produces
    a lower brightness score.
    """

    # Smaller magnitude = brighter star
    catalog_magnitudes = np.array([
        1.0,
        2.0,
        3.0
    ])

    # Correct observed brightness
    observed_flux_correct = np.array([
        3000,
        2000,
        1000
    ])

    score_correct = brightness_score(
        observed_flux_correct,
        catalog_magnitudes
    )

    # Wrong brightness ordering
    observed_flux_wrong = np.array([
        1000,
        3000,
        2000
    ])

    score_wrong = brightness_score(
        observed_flux_wrong,
        catalog_magnitudes
    )

    print("=" * 60)
    print("TEST CASE 5")
    print("BRIGHTNESS VERIFICATION")
    print("=" * 60)

    print(f"Correct Brightness Score : {score_correct:.4f}")
    print(f"Wrong Brightness Score   : {score_wrong:.4f}")

    assert score_wrong < score_correct, (
        f"Expected wrong brightness ordering to have a lower score "
        f"than correct ordering ({score_wrong} >= {score_correct})"
    )

    print("\nTEST RESULT : PASS")


if __name__ == "__main__":
    test_brightness_ordering()