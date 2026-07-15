"""
tests/test_triangle.py

TEST CASE 1

Verify that the Triangle Match branch returns candidates
when exactly three stars are available.

Expected:
Triangle matcher should return one or more candidates.
"""

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import CACHE_FOV
from runtime.triangle_match import triangle_match


def test_triangle_match():
    """
    Test triangle matching with a 3-star observation.
    """

    print("=" * 60)
    print("TEST CASE 1")
    print("TRIANGLE MATCH")
    print("=" * 60)

    vectors = np.load(CACHE_FOV)

    assert len(vectors) >= 3, (
        "Not enough catalog stars in FOV to build a triangle."
    )

    observed = vectors[:3]

    print(f"Observed Stars : {len(observed)}")

    candidates = triangle_match(observed)

    print(f"Candidates Found : {len(candidates)}")

    assert len(candidates) > 0, (
        "Triangle match returned no candidates."
    )

    best = candidates[0]

    print("\nCandidate IDs")
    print(best["catalog_ids"])

    print("\nBrightness Score")
    print(best["brightness_score"])

    assert "catalog_ids" in best
    assert "brightness_score" in best

    print("\nTEST RESULT : PASS")


if __name__ == "__main__":
    test_triangle_match()