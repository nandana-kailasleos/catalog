<<<<<<< HEAD
"""
tests/test_noise.py

TEST CASE 3
Noisy Observation

Expected:
Small Gaussian noise on the observed unit vectors (well within
centroid/measurement error budget) should not prevent identification.
"""

=======
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
<<<<<<< HEAD
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
=======
sys.path.insert(0, str(ROOT))
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a

import numpy as np

from config import CACHE_FOV
from runtime.identify import identify_stars

<<<<<<< HEAD

def test_noisy_observation():
    vectors = np.load(CACHE_FOV)

    np.random.seed(42)
    noise = np.random.normal(0, 0.0001, vectors.shape)

    vectors_noisy = vectors + noise
    vectors_noisy /= np.linalg.norm(vectors_noisy, axis=1, keepdims=True)

    results = identify_stars(vectors_noisy)

    assert len(results) > 0, "No candidates survived small-noise perturbation"


if __name__ == "__main__":
    test_noisy_observation()
    print("PASS: identification is robust to small measurement noise")
=======
print("="*60)
print("TEST CASE 3")
print("NOISY OBSERVATION")
print("="*60)

vectors = np.load(CACHE_FOV)

np.random.seed(42)

noise = np.random.normal(
    0,
    0.0001,
    vectors.shape
)

vectors_noisy = vectors + noise

vectors_noisy /= np.linalg.norm(
    vectors_noisy,
    axis=1,
    keepdims=True
)

results = identify_stars(vectors_noisy)

print("Candidates Found :", len(results))

if len(results) > 0:
    print("\nTEST RESULT : PASS")
else:
    print("\nTEST RESULT : FAIL")
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
