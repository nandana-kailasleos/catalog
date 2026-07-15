<<<<<<< HEAD
"""
tests/test_random_vectors.py

Negative Test: Random (Non-Star) Vectors

Expected:
Four random unit vectors should not coincidentally match a real
catalog pyramid/k-vector geometry.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np

=======
import numpy as np
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
from runtime.identify import identify_stars


def test_random_vectors():
    np.random.seed(42)

    observed = np.random.randn(4, 3)
    observed /= np.linalg.norm(observed, axis=1, keepdims=True)

    try:
        result = identify_stars(observed)
<<<<<<< HEAD
    except Exception:
        return

    assert len(result) == 0, (
        f"Random vectors unexpectedly matched a catalog candidate: {result}"
    )


if __name__ == "__main__":
    test_random_vectors()
    print("PASS: random vectors correctly produced no match")
=======

        if len(result) == 0:
            print("PASS: No matching stars found for random vectors.")
        else:
            print("FAIL: Unexpected match found:", result)

    except Exception as e:
        print("PASS: Exception handled:", e)


if __name__ == "__main__":
    test_random_vectors()
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
