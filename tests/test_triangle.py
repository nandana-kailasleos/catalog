"""
<<<<<<< HEAD
tests/test_triangle.py

TEST CASE 1
Verify that the Triangle Match branch returns candidates when
exactly three stars are available.
=======
test_triangle.py

Test Case 1
-----------
Verify that the Triangle Match branch is selected
when exactly three stars are available.

Expected Result
---------------
PASS:
    Triangle matcher returns one or more candidate IDs.

FAIL:
    No candidates returned.
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
"""

import sys
from pathlib import Path
<<<<<<< HEAD

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
=======
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import CACHE_FOV
from runtime.triangle_match import triangle_match


<<<<<<< HEAD
def test_triangle_match():
    vectors = np.load(CACHE_FOV)
    assert len(vectors) >= 3, "Not enough catalog stars in FOV to build a triangle"

    observed = vectors[:3]
    candidates = triangle_match(observed)

    assert len(candidates) > 0, "Triangle match returned no candidates"

    best = candidates[0]
    assert "catalog_ids" in best
    assert "brightness_score" in best


if __name__ == "__main__":
    test_triangle_match()
    print("PASS: triangle match returned a candidate for a 3-star frame")
=======
def main():

    print("=" * 60)
    print("TEST CASE 1")
    print("TRIANGLE MATCH")
    print("=" * 60)

    vectors = np.load(CACHE_FOV)

    if len(vectors) < 3:
        print("FAIL : Less than three stars in FOV.")
        return

    observed = vectors[:3]

    print(f"Observed Stars : {len(observed)}")

    candidates = triangle_match(observed)

    print(f"Candidates Found : {len(candidates)}")

    if len(candidates) == 0:

        print("\nTEST RESULT : FAIL")

    else:

        print("\nTEST RESULT : PASS")

        best = candidates[0]

        print("\nCandidate IDs")

        print(best["catalog_ids"])

        print("\nBrightness Score")

        print(best["brightness_score"])


if __name__ == "__main__":
    main()
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
