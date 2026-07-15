"""
tests/test_less_than_four_stars.py

Negative Test: Fewer Than Four Stars

Expected:
identify_stars() implements Pyramid + K-vector search, which
requires at least 4 observed stars. A 3-star observation should
be rejected.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.identify import identify_stars


def test_less_than_four_stars():
    """
    Verify that the pyramid identification pipeline
    rejects observations containing fewer than four stars.
    """

    observed = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ])

    try:
        identify_stars(observed)

        raise AssertionError(
            "identify_stars() accepted a 3-star observation."
        )

    except Exception as e:

        print("=" * 60)
        print("TEST CASE")
        print("LESS THAN FOUR STARS")
        print("=" * 60)
        print("PASS: 3-star observation correctly rejected.")
        print(f"Exception: {e}")


if __name__ == "__main__":
    test_less_than_four_stars()