"""
<<<<<<< HEAD
tests/test_brightness.py

TEST CASE 5
Brightness Verification

Expected:
Changing the observed brightness order (relative to catalog
magnitude order) should lower the brightness consistency score.
=======
TEST CASE 5

Brightness Verification

Expected:
Changing the observed brightness order should
change the brightness score.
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

from simulator.brightness_match import brightness_score

<<<<<<< HEAD

def test_brightness_ordering():
    # Smaller magnitude = brighter star.
    catalog_magnitudes = np.array([1.0, 2.0, 3.0])

    # Correct ordering: larger flux = brighter.
    observed_flux_correct = np.array([3000, 2000, 1000])
    score_correct = brightness_score(observed_flux_correct, catalog_magnitudes)

    # Wrong ordering.
    observed_flux_wrong = np.array([1000, 3000, 2000])
    score_wrong = brightness_score(observed_flux_wrong, catalog_magnitudes)

    assert score_wrong < score_correct, (
        f"Wrong brightness ordering scored {score_wrong}, "
        f"expected lower than correct ordering score {score_correct}"
    )


if __name__ == "__main__":
    test_brightness_ordering()
    print("PASS: brightness scoring penalizes wrong ordering")
=======
print("=" * 60)
print("TEST CASE 5")
print("BRIGHTNESS VERIFICATION")
print("=" * 60)

# ------------------------------------------------------------
# Catalog magnitudes
# (smaller magnitude = brighter star)
# ------------------------------------------------------------

catalog_magnitudes = np.array([
    1.0,
    2.0,
    3.0
])

# ------------------------------------------------------------
# Correct observed brightness
# (larger flux = brighter)
# ------------------------------------------------------------

observed_flux_correct = np.array([
    3000,
    2000,
    1000
])

score1 = brightness_score(
    observed_flux_correct,
    catalog_magnitudes
)

# ------------------------------------------------------------
# Wrong brightness ordering
# ------------------------------------------------------------

observed_flux_wrong = np.array([
    1000,
    3000,
    2000
])

score2 = brightness_score(
    observed_flux_wrong,
    catalog_magnitudes
)

print("\nCorrect Brightness Score")
print(score1)

print("\nWrong Brightness Score")
print(score2)

print()

if score2 < score1:
    print("TEST RESULT : PASS")
else:
    print("TEST RESULT : FAIL")
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
