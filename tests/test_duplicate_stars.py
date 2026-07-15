<<<<<<< HEAD
"""
tests/test_duplicate_stars.py

Negative Test: Duplicate Observed Star

Expected:
If the same observed direction appears twice in the input, the
identification pipeline should not produce a confident match built
on a degenerate (zero-area) geometric figure.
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


def test_duplicate_stars():
<<<<<<< HEAD
=======
    # Same star repeated twice
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
    star = np.array([1.0, 0.0, 0.0])

    observed = np.array([
        star,
        star,
        [0.0, 1.0, 0.0],
<<<<<<< HEAD
        [0.0, 0.0, 1.0],
=======
        [0.0, 0.0, 1.0]
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
    ])

    try:
        result = identify_stars(observed)
<<<<<<< HEAD
    except Exception:
        # Raising is an acceptable way to reject a degenerate input.
        return

    assert len(result) == 0, (
        "Duplicate/degenerate star geometry produced a candidate "
        f"match instead of being rejected: {result}"
    )


if __name__ == "__main__":
    test_duplicate_stars()
    print("PASS: duplicate stars correctly rejected")
=======

        if len(result) == 0:
            print("PASS: Duplicate stars were rejected.")
        else:
            print("Algorithm Output:", result)
            print("NOTE: Your current algorithm does not explicitly detect duplicate stars.")

    except Exception as e:
        print("PASS: Exception handled:", e)


if __name__ == "__main__":
    test_duplicate_stars()
>>>>>>> cc3e6bda796d14bf93f84af3f53e9438d92c3b8a
