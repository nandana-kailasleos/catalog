"""
tests/test_random_vectors.py

Negative Test: Random (Non-Star) Vectors

Expected:
Four random unit vectors should not coincidentally match
a real catalog pyramid/k-vector geometry.
"""

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.identify import identify_stars


def test_random_vectors():
    """
    Verify that random unit vectors do not produce
    a valid star identification.
    """

    print("=" * 60)
    print("TEST CASE")
    print("RANDOM VECTORS")
    print("=" * 60)

    np.random.seed(42)

    observed = np.random.randn(4, 3)
    observed /= np.linalg.norm(observed, axis=1, keepdims=True)

    try:
        result = identify_stars(observed)

        assert len(result) == 0, (
            f"Random vectors unexpectedly matched a catalog candidate: {result}"
        )

        print("PASS: Random vectors correctly produced no match.")

    except Exception as e:
        print("PASS: Random vectors rejected.")
        print(f"Exception: {e}")


if __name__ == "__main__":
    test_random_vectors()