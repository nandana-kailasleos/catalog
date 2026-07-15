"""
tests/test_pyramid.py

TEST CASE 2

Verify that a 4-star observation uses the
Pyramid + K-vector identification branch and
recovers the correct catalog IDs.
"""

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import CACHE_FOV, CACHE_FOV_IDX
from runtime.identify import identify_stars


def test_pyramid_kvector_identification():
    """
    Verify Pyramid + K-vector identification.
    """

    print("=" * 60)
    print("TEST CASE 2")
    print("PYRAMID + K-VECTOR")
    print("=" * 60)

    observed_vectors = np.load(CACHE_FOV)
    catalog_ids = np.load(CACHE_FOV_IDX)

    print(f"Observed Stars : {len(observed_vectors)}")

    # Use first four stars
    quad_vectors = observed_vectors[:4]

    expected_ids = tuple(int(i) for i in catalog_ids[:4])

    print("Expected Catalog IDs :", expected_ids)

    # Run identification
    results = identify_stars(quad_vectors)

    print("\nCandidates Found :", len(results))

    assert len(results) > 0, "No candidates found."

    best = results[0]

    print("\nRecovered Catalog IDs")
    print(best["catalog_ids"])

    assert set(best["catalog_ids"]) == set(expected_ids), (
        f"Recovered IDs {best['catalog_ids']} "
        f"do not match expected IDs {expected_ids}"
    )

    print("\nTEST RESULT : PASS")

    if "mapping" in best:
        print("\nMapping")
        for obs, cat in best["mapping"].items():
            print(f"Observed {obs} --> Catalog {cat}")


if __name__ == "__main__":
    test_pyramid_kvector_identification()