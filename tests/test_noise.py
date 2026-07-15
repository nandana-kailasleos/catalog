"""
tests/test_noise.py

TEST CASE 3

Noisy Observation

Expected:
Small Gaussian noise added to the observed unit vectors
should not prevent successful identification.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from config import CACHE_FOV
from runtime.identify import identify_stars


def test_noisy_observation():
    """
    Verify that the identification algorithm remains
    robust under small Gaussian noise.
    """

    print("=" * 60)
    print("TEST CASE 3")
    print("NOISY OBSERVATION")
    print("=" * 60)

    vectors = np.load(CACHE_FOV)

    np.random.seed(42)

    noise = np.random.normal(
        loc=0.0,
        scale=0.0001,
        size=vectors.shape
    )

    vectors_noisy = vectors + noise

    # Normalize vectors
    vectors_noisy /= np.linalg.norm(
        vectors_noisy,
        axis=1,
        keepdims=True
    )

    results = identify_stars(vectors_noisy)

    print(f"Candidates Found : {len(results)}")

    assert len(results) > 0, (
        "Identification failed after adding small Gaussian noise."
    )

    print("\nTEST RESULT : PASS")


if __name__ == "__main__":
    test_noisy_observation()