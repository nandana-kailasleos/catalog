# ============================================================
# pyramid_search.py — Step 5b (runtime)
#
# Searches the Pyramid database for catalog star quadruples whose
# (largest_edge, ratio1, ratio2) descriptor matches an observed
# quadruple within tolerance.
#
# Loaded lazily (same pattern as runtime/kvector_search.py) so
# importing this module doesn't fail just because the database
# hasn't been built yet — it only loads on first search_pyramid()
# call, and reload() can force a refresh after a rebuild.
# ============================================================

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import PYRAMID_DB_FILE


_largest_edge = None
_ratio1 = None
_ratio2 = None
_star1 = None
_star2 = None
_star3 = None
_star4 = None


def _load_pyramid_db():
    if not PYRAMID_DB_FILE.exists():
        raise FileNotFoundError(
            f"Pyramid database not found: {PYRAMID_DB_FILE}\n"
            f"Run database/build_pyramid.py first."
        )

    db = np.load(PYRAMID_DB_FILE)
    return (
        db["largest_edge"],
        db["ratio1"],
        db["ratio2"],
        db["star1"],
        db["star2"],
        db["star3"],
        db["star4"],
    )


def _ensure_loaded():
    global _largest_edge, _ratio1, _ratio2, _star1, _star2, _star3, _star4
    if _largest_edge is None:
        print("Loading Pyramid database into memory...")
        (_largest_edge, _ratio1, _ratio2,
         _star1, _star2, _star3, _star4) = _load_pyramid_db()
        print(f"Pyramid database ready: {len(_largest_edge)} pyramids loaded.")


def search_pyramid(edge, r1, r2, edge_tol=0.003, ratio_tol=0.02):
    """
    Find catalog star quadruples whose pyramid descriptor is within
    tolerance of an observed (edge, r1, r2) descriptor.

    Parameters
    ----------
    edge      : float — observed largest angular edge, radians
    r1        : float — observed ratio1 = second-largest / largest edge
    r2        : float — observed ratio2 = third-largest / largest edge
    edge_tol  : float — tolerance on the largest edge, radians
    ratio_tol : float — tolerance on the edge ratios

    Returns
    -------
    List of (star1, star2, star3, star4) catalog row-index tuples.
    """
    _ensure_loaded()

    mask = (
        (np.abs(_largest_edge - edge) < edge_tol)
        & (np.abs(_ratio1 - r1) < ratio_tol)
        & (np.abs(_ratio2 - r2) < ratio_tol)
    )

    indices = np.where(mask)[0]

    return [
        (int(_star1[idx]), int(_star2[idx]), int(_star3[idx]), int(_star4[idx]))
        for idx in indices
    ]


def reload():
    """Force reload of the Pyramid database from disk."""
    global _largest_edge, _ratio1, _ratio2, _star1, _star2, _star3, _star4
    _largest_edge = _ratio1 = _ratio2 = _star1 = _star2 = _star3 = _star4 = None
    _ensure_loaded()


if __name__ == "__main__":
    try:
        edge = float(input("Enter largest edge angle (degrees): "))
        r1 = float(input("Enter ratio1 (second/largest edge): "))
        r2 = float(input("Enter ratio2 (third/largest edge): "))

        matches = search_pyramid(np.radians(edge), r1, r2)

        print(f"\nTotal matches found: {len(matches)}")
        for i, quad in enumerate(matches, 1):
            print(f"  {i}. stars = {quad}")

    except FileNotFoundError as e:
        print(f"ERROR: {e}")
