<<<<<<< HEAD
"""
tests/test_less_than_four_stars.py

Negative Test: Fewer Than Four Stars

Expected:
identify_stars() implements Pyramid + K-vector search, which needs
at least 4 stars. It must reject a 3-star observation instead of
silently mis-identifying it (Triangle Search is the correct path
for 3-star frames -- see test_triangle.py).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

=======
# tests/test_less_than_four_stars.py

import numpy as np
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
from runtime.identify import identify_stars


def test_less_than_four_stars():
    observed = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
<<<<<<< HEAD
        [0.0, 0.0, 1.0],
    ])

    try:
        identify_stars(observed)
    except Exception:
        return

    raise AssertionError("identify_stars() accepted a 3-star input on the pyramid path")


if __name__ == "__main__":
    test_less_than_four_stars()
    print("PASS: 3-star input correctly rejected by pyramid path")
=======
        [0.0, 0.0, 1.0]
    ])

    try:
        result = identify_stars(observed)
        print("Unexpected Success:", result)
    except Exception as e:
        print("PASS:", e)


if __name__ == "__main__":
    test_less_than_four_stars()
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
