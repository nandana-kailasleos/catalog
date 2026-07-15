"""
tests/test_rotation.py

TEST CASE 7

Rotation Invariance Test

Expected:
Rotating the observed star vectors should NOT change the
identified catalog star IDs because the algorithm uses
inter-star angular geometry, not absolute orientation.
"""

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.identify import identify_stars
from config import CACHE_FOV


def test_rotation_invariance():
    """
    Verify that rotating the observed vectors does not
    change the identified catalog stars.
    """

    print("=" * 60)
    print("TEST CASE 7")
    print("ROTATION INVARIANCE")
    print("=" * 60)

    # Load observed vectors
    vectors = np.load(CACHE_FOV)

    # Rotation matrix (10° about Z-axis)
    theta = np.deg2rad(10.0)

    R = np.array([
        [np.cos(theta), -np.sin(theta), 0.0],
        [np.sin(theta),  np.cos(theta), 0.0],
        [0.0,            0.0,           1.0],
    ])

    # Rotate vectors
    rotated_vectors = vectors @ R.T

    # Identify stars
    original = identify_stars(vectors)
    rotated = identify_stars(rotated_vectors)

    print(f"\nOriginal Candidates : {len(original)}")
    print(f"Rotated Candidates  : {len(rotated)}")

    assert len(original) > 0, "No candidates found for original vectors."
    assert len(rotated) > 0, "No candidates found for rotated vectors."

    original_ids = original[0]["catalog_ids"]
    rotated_ids = rotated[0]["catalog_ids"]

    print("\nOriginal IDs")
    print(original_ids)

    print("\nRecovered IDs")
    print(rotated_ids)

    assert original_ids == rotated_ids, (
        f"Rotation changed the identified stars:\n"
        f"Original : {original_ids}\n"
        f"Rotated  : {rotated_ids}"
    )

    print("\nTEST RESULT : PASS")


if __name__ == "__main__":
    test_rotation_invariance()