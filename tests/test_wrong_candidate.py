"""
tests/test_wrong_candidate.py

TEST CASE 4
Wrong Candidate Rejection

Expected:
Polygon Verification or RANSAC should reject an intentionally
incorrect catalog mapping (one star ID swapped for a wrong one).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.identify import identify_stars
from runtime.polygon_verify import verify_candidates
from runtime.ransac_verify import ransac_verify
from config import CACHE_FOV


def test_wrong_candidate_rejection():

    # Load observed star vectors
    vectors = np.load(CACHE_FOV)

    # Generate normal candidates
    results = identify_stars(vectors)

    assert len(results) > 0, (
        "No candidates produced by identify_stars()"
    )

    # Copy first valid candidate
    wrong_candidate = results[0].copy()

    # Replace one correct star ID with wrong ID
    wrong_ids = list(wrong_candidate["catalog_ids"])

    wrong_ids[0] = (wrong_ids[0] + 5) % len(vectors)

    wrong_candidate["catalog_ids"] = tuple(wrong_ids)

    # Run polygon verification
    verified = verify_candidates(
        [wrong_candidate],
        vectors
    )

    # Case 1: Polygon verification rejected it
    if len(verified) == 0:
        return

    # Case 2: Passed polygon verification, RANSAC must reject
    best = ransac_verify(
        verified,
        vectors
    )

    assert best is None, (
        "Incorrect candidate survived both polygon verification "
        "and RANSAC"
    )


if __name__ == "__main__":

    test_wrong_candidate_rejection()

    print(
        "PASS: incorrect candidate mapping was rejected"
    )