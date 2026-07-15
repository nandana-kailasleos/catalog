# ============================================================
# polygon_match.py
#
# Runtime Polygon Matcher
#
# Loads the polygon database and performs nearest-neighbor
# searches using a KD-Tree.
#
# Pipeline
#
# Candidate Star IDs
#        │
# Polygon Verification
#        │
# Candidate Polygons
# ============================================================

from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent

POLYGON_DB = ROOT / "database" / "polygon_database.npz"


_tree = None
_polygon_ids = None
_polygon_descriptors = None


# ============================================================
# Load Database
# ============================================================

def _load_database():

    global _tree
    global _polygon_ids
    global _polygon_descriptors

    if not POLYGON_DB.exists():
        raise FileNotFoundError(
            f"Polygon database not found:\n{POLYGON_DB}\n"
            "Run: python -m database.build_polygon"
        )

    print("=" * 60)
    print("LOADING POLYGON DATABASE")
    print("=" * 60)

    db = np.load(POLYGON_DB)

    _polygon_ids = db["polygon_ids"]
    _polygon_descriptors = db["polygon_descriptors"]

    print(f"Polygons Loaded : {len(_polygon_ids):,}")

    print("Building KD-Tree...")

    _tree = cKDTree(_polygon_descriptors)

    print("KD-Tree Ready")
    print("=" * 60)


def _ensure_loaded():

    if _tree is None:
        _load_database()


# ============================================================
# Polygon Search
# ============================================================

def find_matches(query_descriptor, top_k=10):
    """
    Find the closest polygon descriptors.

    Parameters
    ----------
    query_descriptor : ndarray (6,)
        Polygon descriptor.

    top_k : int
        Number of nearest neighbors.

    Returns
    -------
    polygon_ids : ndarray
        Candidate polygon star IDs.

    distances : ndarray
        Descriptor distances.
    """

    _ensure_loaded()

    distances, indices = _tree.query(
        query_descriptor,
        k=top_k,
    )

    if np.isscalar(indices):
        indices = np.array([indices])
        distances = np.array([distances])

    return (
        _polygon_ids[indices],
        distances,
    )


# ============================================================
# Reload Database
# ============================================================

def reload():

    global _tree
    global _polygon_ids
    global _polygon_descriptors

    _tree = None
    _polygon_ids = None
    _polygon_descriptors = None

    _ensure_loaded()


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    _ensure_loaded()

    print("\nRunning Polygon Search Test...\n")

    descriptor = _polygon_descriptors[0]

    ids, distances = find_matches(
        descriptor,
        top_k=5,
    )

    print("Top 5 Matches")
    print("-" * 40)

    for i, (poly, dist) in enumerate(zip(ids, distances), 1):

        print(
            f"{i:2d}. {tuple(poly)}    Distance = {dist:.8f}"
        )