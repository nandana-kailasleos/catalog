"""
<<<<<<< HEAD
tests/test_pyramid.py

TEST CASE 2
Verify that a 4-star observation uses the Pyramid + K-vector
identification branch and recovers the correct catalog IDs.
=======
TEST CASE 2

Verify that a 4-star observation uses the
Pyramid + K-vector identification branch.
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
"""

import sys
from pathlib import Path
<<<<<<< HEAD

=======
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import CACHE_FOV, CACHE_FOV_IDX
from runtime.identify import identify_stars

<<<<<<< HEAD

def test_pyramid_kvector_identification():
    observed_vectors = np.load(CACHE_FOV)
    catalog_ids = np.load(CACHE_FOV_IDX)

    quad_vectors = observed_vectors[:4]
    expected_ids = tuple(int(i) for i in catalog_ids[:4])

    results = identify_stars(quad_vectors)

    assert len(results) > 0, "Pyramid + K-vector search found no candidates"

    best = results[0]

    assert set(best["catalog_ids"]) == set(expected_ids), (
        f"Recovered IDs {best['catalog_ids']} do not match "
        f"expected IDs {expected_ids}"
    )


if __name__ == "__main__":
    test_pyramid_kvector_identification()
    print("PASS: pyramid + k-vector search recovered correct catalog IDs")
=======
print("=" * 60)
print("TEST CASE 2")
print("PYRAMID + K-VECTOR")
print("=" * 60)

# --------------------------------------------------------
# Load FOV stars
# --------------------------------------------------------

observed_vectors = np.load(CACHE_FOV)
catalog_ids = np.load(CACHE_FOV_IDX)

print(f"Observed Stars : {len(observed_vectors)}")

# --------------------------------------------------------
# Use first four stars
# --------------------------------------------------------

quad_vectors = observed_vectors[:4]

expected_ids = tuple(int(i) for i in catalog_ids[:4])

print("Expected Catalog IDs :", expected_ids)

# --------------------------------------------------------
# Run identification
# --------------------------------------------------------

results = identify_stars(quad_vectors)

print("\nCandidates Found :", len(results))

if len(results) == 0:
    print("\nTEST RESULT : FAIL")
    sys.exit()

best = results[0]

print("\nRecovered Catalog IDs")
print(best["catalog_ids"])

if set(best["catalog_ids"]) == set(expected_ids):
    print("\nTEST RESULT : PASS")
else:
    print("\nTEST RESULT : FAIL")

print("\nMapping")
for obs, cat in best["mapping"].items():
    print(f"Observed {obs} --> Catalog {cat}")
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
