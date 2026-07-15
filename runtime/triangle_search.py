# ============================================================
# triangle_search.py — Runtime Triangle Search
#
# Searches the Triangle database for catalog star triples whose
# (largest_edge, ratio1, ratio2) descriptor matches an observed
# triangle.
#
# Built to match the style of runtime/pyramid_search.py.
# ============================================================

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import TRIANGLE_DB_FILE


_largest_edge = None
_ratio1 = None
_ratio2 = None

_star1 = None
_star2 = None
_star3 = None


def _load_triangle_db():

    if not TRIANGLE_DB_FILE.exists():
        raise FileNotFoundError(
            f"Triangle database not found: {TRIANGLE_DB_FILE}\n"
            "Run database/build_triangle.py first."
        )

    db = np.load(TRIANGLE_DB_FILE)

    return (
        db["largest_edge"],
        db["ratio1"],
        db["ratio2"],
        db["star1"],
        db["star2"],
        db["star3"],
    )


def _ensure_loaded():

    global _largest_edge
    global _ratio1
    global _ratio2

    global _star1
    global _star2
    global _star3

    if _largest_edge is None:

        print("Loading Triangle database...")

        (
            _largest_edge,
            _ratio1,
            _ratio2,
            _star1,
            _star2,
            _star3,
        ) = _load_triangle_db()

        print(f"Triangle database ready: {len(_largest_edge)} triangles loaded.")


def search_triangle(edge,
                    r1,
                    r2,
                    edge_tol=0.003,
                    ratio_tol=0.02):
    """
    Search the triangle database.

    Parameters
    ----------
    edge : float
        Largest edge (radians)

    r1 : float
        second_largest / largest

    r2 : float
        smallest / largest

    Returns
    -------
    List of catalog star triples
    """

    _ensure_loaded()

    mask = (
        (np.abs(_largest_edge - edge) < edge_tol)
        &
        (np.abs(_ratio1 - r1) < ratio_tol)
        &
        (np.abs(_ratio2 - r2) < ratio_tol)
    )

    idx = np.where(mask)[0]

    return [

        (
            int(_star1[i]),
            int(_star2[i]),
            int(_star3[i]),
        )

        for i in idx

    ]


def reload():

    global _largest_edge
    global _ratio1
    global _ratio2

    global _star1
    global _star2
    global _star3

    _largest_edge = None
    _ratio1 = None
    _ratio2 = None

    _star1 = None
    _star2 = None
    _star3 = None

    _ensure_loaded()


if __name__ == "__main__":

    try:

        edge = float(input("Largest edge (degrees): "))
        r1 = float(input("ratio1 : "))
        r2 = float(input("ratio2 : "))

        matches = search_triangle(
            np.radians(edge),
            r1,
            r2,
        )

        print(f"\nMatches found : {len(matches)}")

        for i, tri in enumerate(matches, 1):
            print(f"{i}. {tri}")

    except FileNotFoundError as e:
        print(e)