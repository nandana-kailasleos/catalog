"""
<<<<<<< HEAD
tests/test_wrong_candidate.py

TEST CASE 4
Wrong Candidate Rejection

Expected:
Polygon Verification or RANSAC should reject an intentionally
incorrect catalog mapping (one star ID swapped for a wrong one).
=======
TEST CASE 4

Wrong Candidate Rejection

Expected:
Polygon Verification or RANSAC should reject
an intentionally incorrect catalog mapping.
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
"""

import sys
from pathlib import Path

<<<<<<< HEAD
ROOT = Path(__file__).resolve().parent.parent
=======
# ------------------------------------------------------------
# Add project root to Python path
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.identify import identify_stars
from runtime.polygon_verify import verify_candidates
from runtime.ransac_verify import ransac_verify
from config import CACHE_FOV

<<<<<<< HEAD

def test_wrong_candidate_rejection():
    vectors = np.load(CACHE_FOV)

    results = identify_stars(vectors)
    assert len(results) > 0, "No candidates produced by identify_stars()"

    wrong_candidate = results[0].copy()

    wrong_ids = list(wrong_candidate["catalog_ids"])
    wrong_ids[0] = (wrong_ids[0] + 5) % len(vectors)
    wrong_candidate["catalog_ids"] = tuple(wrong_ids)

    verified = verify_candidates([wrong_candidate], vectors)

    if len(verified) == 0:
        # Rejected at polygon verification -- correct behavior.
        return

    best = ransac_verify(verified, vectors)

    assert best is None, (
        "Incorrect candidate survived both polygon verification and RANSAC"
    )


if __name__ == "__main__":
    test_wrong_candidate_rejection()
    print("PASS: incorrect candidate mapping was rejected")
=======
print("=" * 60)
print("TEST CASE 4")
print("WRONG CANDIDATE REJECTION")
print("=" * 60)

# ------------------------------------------------------------
# Load observed vectors
# ------------------------------------------------------------

vectors = np.load(CACHE_FOV)

# ------------------------------------------------------------
# Identify stars normally
# ------------------------------------------------------------

results = identify_stars(vectors)

print("Original Candidates :", len(results))

if len(results) == 0:
    print("\nTEST FAILED")
    print("No candidates produced by identify_stars().")
    sys.exit()

# ------------------------------------------------------------
# Take the first candidate
# ------------------------------------------------------------

wrong_candidate = results[0].copy()

print("\nOriginal Catalog IDs :")
print(wrong_candidate["catalog_ids"])

# ------------------------------------------------------------
# Corrupt one catalog ID intentionally
# ------------------------------------------------------------

wrong_ids = list(wrong_candidate["catalog_ids"])

wrong_ids[0] = (wrong_ids[0] + 5) % len(vectors)

wrong_candidate["catalog_ids"] = tuple(wrong_ids)

print("\nModified Catalog IDs :")
print(wrong_candidate["catalog_ids"])

# ------------------------------------------------------------
# Polygon Verification
# ------------------------------------------------------------

verified = verify_candidates(
    [wrong_candidate],
    vectors
)

# ------------------------------------------------------------
# Polygon rejected immediately
# ------------------------------------------------------------

if len(verified) == 0:

    print("\nPolygon Verification : PASS")
    print("Incorrect candidate rejected.")

# ------------------------------------------------------------
# Otherwise RANSAC should reject
# ------------------------------------------------------------

else:

    best = ransac_verify(
        verified,
        vectors
    )

    if best is None:

        print("\nRANSAC Verification : PASS")
        print("Incorrect candidate rejected.")

    else:

        print("\nTEST RESULT : FAIL")
        print("Incorrect candidate survived verification.")
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
