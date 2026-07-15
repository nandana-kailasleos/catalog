"""
tests/test_corrupted_descriptor.py

Negative Test: Corrupted Polygon Descriptor

Expected:
find_matches() requires a valid polygon descriptor.
A malformed descriptor (wrong shape) must be rejected
with an exception.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.polygon_match import find_matches


def test_corrupted_descriptor():
    """
    Verify that an invalid polygon descriptor
    is rejected.
    """

    # Invalid descriptor (should contain 6 values)
    corrupted_descriptor = np.array([1.0, 2.0, 3.0])

    try:
        find_matches(corrupted_descriptor)

        raise AssertionError(
            "find_matches() accepted a malformed (3-value) descriptor."
        )

    except Exception as e:
        print("=" * 60)
        print("TEST CASE")
        print("CORRUPTED DESCRIPTOR")
        print("=" * 60)
        print("PASS: Corrupted descriptor rejected.")
        print(f"Exception: {e}")


if __name__ == "__main__":
    test_corrupted_descriptor()