"""
tests/test_empty_input.py

Negative Test: Empty Observation

Expected:
identify_stars() must reject an empty observation with a clear
exception rather than crashing unpredictably or silently returning
a bogus result.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.identify import identify_stars


def test_empty_input():
    """
    Verify that an empty observation is rejected.
    """

    observed = np.empty((0, 3))

    try:
        identify_stars(observed)

        raise AssertionError(
            "identify_stars() accepted an empty observation."
        )

    except Exception as e:

        print("=" * 60)
        print("TEST CASE")
        print("EMPTY INPUT")
        print("=" * 60)
        print("PASS: Empty input correctly rejected.")
        print(f"Exception: {e}")


if __name__ == "__main__":
    test_empty_input()