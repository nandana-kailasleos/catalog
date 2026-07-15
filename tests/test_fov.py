"""
tests/test_fov.py

FOV Robustness Test

Expected:
filter_fov() should run without error across the sensor's supported
FOV range, and a larger FOV should never return fewer catalog stars
than a smaller FOV at the same boresight.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import BORESIGHT_RA_DEG, BORESIGHT_DEC_DEG
from preprocessing.filter_catalog import filter_fov


def test_fov_robustness():
    """
    Verify that increasing the FOV never decreases
    the number of stars returned.
    """

    fovs = [2, 3, 5]
    counts = []

    print("=" * 60)
    print("TEST CASE 6")
    print("FOV ROBUSTNESS")
    print("=" * 60)

    for fov in fovs:

        vectors, indices = filter_fov(
            BORESIGHT_RA_DEG,
            BORESIGHT_DEC_DEG,
            fov
        )

        print(f"FOV = {fov}°  -->  {len(vectors)} stars")

        assert len(vectors) == len(indices)

        counts.append(len(vectors))

    # Wider FOV should contain at least as many stars
    assert counts == sorted(counts), (
        f"Star counts are not monotonic: {counts}"
    )

    print("\nTEST RESULT : PASS")


if __name__ == "__main__":
    test_fov_robustness()