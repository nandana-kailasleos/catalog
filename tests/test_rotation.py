"""
<<<<<<< HEAD
tests/test_rotation.py

TEST CASE 7
Rotation Invariance Test

Expected:
Rotating the observed star vectors should NOT change the identified
catalog star IDs, since star ID matching depends on inter-star
angles, not absolute orientation.
=======
TEST CASE 7

Rotation Invariance Test

Expected:
Rotating the observed star vectors should NOT
change the identified catalog star IDs.
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
<<<<<<< HEAD
=======

>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

from runtime.identify import identify_stars
from config import CACHE_FOV

<<<<<<< HEAD

def test_rotation_invariance():
    vectors = np.load(CACHE_FOV)

    theta = np.deg2rad(10.0)
    R = np.array([
        [np.cos(theta), -np.sin(theta), 0],
        [np.sin(theta),  np.cos(theta), 0],
        [0,              0,             1],
    ])

    rotated_vectors = vectors @ R.T

    original = identify_stars(vectors)
    rotated = identify_stars(rotated_vectors)

    assert len(original) > 0 and len(rotated) > 0, "No candidates found"

    original_ids = original[0]["catalog_ids"]
    rotated_ids = rotated[0]["catalog_ids"]

    assert original_ids == rotated_ids, (
        f"Rotation changed the identified stars: "
        f"{original_ids} -> {rotated_ids}"
    )


if __name__ == "__main__":
    test_rotation_invariance()
    print("PASS: identification is rotation-invariant")
=======
print("=" * 60)
print("TEST CASE 7")
print("ROTATION INVARIANCE")
print("=" * 60)

# ------------------------------------------------------------
# Load observed vectors
# ------------------------------------------------------------

vectors = np.load(CACHE_FOV)

# ------------------------------------------------------------
# Rotation matrix (10° about Z-axis)
# ------------------------------------------------------------

theta = np.deg2rad(10.0)

R = np.array([
    [np.cos(theta), -np.sin(theta), 0],
    [np.sin(theta),  np.cos(theta), 0],
    [0,              0,             1]
])

# Rotate every observed vector
rotated_vectors = vectors @ R.T

# ------------------------------------------------------------
# Identify stars before rotation
# ------------------------------------------------------------

original = identify_stars(vectors)

# ------------------------------------------------------------
# Identify stars after rotation
# ------------------------------------------------------------

rotated = identify_stars(rotated_vectors)

print("\nOriginal Candidates :", len(original))
print("Rotated Candidates :", len(rotated))

if len(original) == 0 or len(rotated) == 0:
    print("\nTEST RESULT : FAIL")
    print("No candidates found.")
    sys.exit()

original_ids = original[0]["catalog_ids"]
rotated_ids = rotated[0]["catalog_ids"]

print("\nOriginal IDs")
print(original_ids)

print("\nRecovered IDs")
print(rotated_ids)

if original_ids == rotated_ids:
    print("\nTEST RESULT : PASS")
else:
    print("\nTEST RESULT : FAIL")
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
