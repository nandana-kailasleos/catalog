"""
<<<<<<< HEAD
tests/test_corrupted_descriptor.py

Negative Test: Corrupted Polygon Descriptor

Expected:
find_matches() requires a 6-value polygon descriptor. A malformed
descriptor (wrong shape) must be rejected with an exception rather
than accepted and matched against the KD-Tree.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

=======
Negative Test: Corrupted Polygon Descriptor
"""

import numpy as np
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
from runtime.polygon_match import find_matches


def test_corrupted_descriptor():
<<<<<<< HEAD
=======

>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
    # Invalid descriptor (should contain 6 values)
    corrupted_descriptor = np.array([1.0, 2.0, 3.0])

    try:
<<<<<<< HEAD
        find_matches(corrupted_descriptor)
    except Exception:
        return

    raise AssertionError("find_matches() accepted a malformed (3-value) descriptor")


if __name__ == "__main__":
    test_corrupted_descriptor()
    print("PASS: corrupted descriptor correctly rejected")
=======
        ids, distances = find_matches(corrupted_descriptor)

        print("FAIL: Corrupted descriptor was accepted.")
        print("Returned IDs:", ids)

    except Exception as e:
        print("PASS: Corrupted descriptor rejected.")
        print("Exception:", e)


if __name__ == "__main__":
    test_corrupted_descriptor()
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
