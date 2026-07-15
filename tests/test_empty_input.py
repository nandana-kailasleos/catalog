<<<<<<< HEAD
"""
tests/test_empty_input.py

Negative Test: Empty Observation

Expected:
identify_stars() must reject an empty observation with a clear
exception rather than crashing unpredictably or silently returning
a bogus result.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

=======
# tests/test_empty_input.py

import numpy as np
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
from runtime.identify import identify_stars


def test_empty_input():
    observed = np.empty((0, 3))

    try:
<<<<<<< HEAD
        identify_stars(observed)
    except Exception:
        return

    raise AssertionError("identify_stars() accepted an empty observation instead of raising")


if __name__ == "__main__":
    test_empty_input()
    print("PASS: empty input correctly rejected")
=======
        result = identify_stars(observed)
        print("PASS:", result)
    except Exception as e:
        print("Handled empty input:", e)


if __name__ == "__main__":
    test_empty_input()
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
