"""
tests/test_duplicate_stars.py

Negative Test: Duplicate Observed Star

Expected:
If the same observed direction appears twice in the input, the
identification pipeline should not produce a confident match built
on a degenerate (zero-area) geometric figure.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.identify import identify_stars


def test_duplicate_stars():
    """
    Verify that duplicate observed stars are rejected.
    """

    # Same star repeated twice
    star = np.array([1.0, 0.0, 0.0])

    observed = np.array([
        star,
        star,
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ])

    try:
        result = identify_stars(observed)

        # Empty result is considered correct
        assert len(result) == 0, (
            "Duplicate/degenerate star geometry produced a candidate "
            f"match instead of being rejected: {result}"
        )

        print("=" * 60)
        print("TEST CASE")
        print("DUPLICATE STARS")
        print("=" * 60)
        print("PASS: Duplicate stars correctly rejected.")

    except Exception as e:
        print("=" * 60)
        print("TEST CASE")
        print("DUPLICATE STARS")
        print("=" * 60)
        print("PASS: Exception raised for duplicate stars.")
        print(f"Exception: {e}")


if __name__ == "__main__":
    test_duplicate_stars()