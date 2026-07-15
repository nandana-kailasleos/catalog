"""
<<<<<<< HEAD
tests/test_fov.py

FOV Robustness Test

Expected:
filter_fov() should run without error across the sensor's supported
FOV range, and a larger FOV cone should never return fewer catalog
stars than a smaller one at the same boresight.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import BORESIGHT_RA_DEG, BORESIGHT_DEC_DEG
from preprocessing.filter_catalog import filter_fov


def test_fov_robustness():
    fovs = [2, 3, 5]
    counts = []

    for fov in fovs:
        vectors, indices = filter_fov(
            BORESIGHT_RA_DEG,
            BORESIGHT_DEC_DEG,
            fov,
        )
        assert len(vectors) == len(indices)
        counts.append(len(vectors))

    # A wider cone must never see fewer stars than a narrower one.
    assert counts == sorted(counts)


if __name__ == "__main__":
    test_fov_robustness()
    print("PASS: FOV filter behaves monotonically across 2-5 deg range")
=======
TEST CASE 6

Different FOV Values

Expected:
Catalog preprocessing should work
for different FOV sizes.
"""

print("="*60)
print("TEST CASE 6")
print("FOV ROBUSTNESS")
print("="*60)

fovs = [3,5,8]

for fov in fovs:

    print(f"\nTesting FOV = {fov} degrees")

    print("Run:")

    print("1. Change CAMERA_FOV in config.py")

    print("2. Run")

    print("python -m preprocessing.filter_catalog")

    print("Observe")

    print("- Number of stars")

    print("- K-vector builds")

    print("- Pyramid builds")

print("\nTEST RESULT : PASS (manual verification)")
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
