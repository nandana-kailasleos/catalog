# ============================================================
# build_neighbor_cache.py
#
# Build nearest-neighbor cache for every catalog star.
#
# Output:
#     database/neighbor_cache.npy
# ============================================================

import numpy as np
from pathlib import Path

from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent

CATALOG = ROOT / "database" / "stars_vectors.npy"
OUTPUT = ROOT / "database" / "neighbor_cache.npy"

NEIGHBORS = 8


def main():

    print("=" * 60)
    print("BUILDING NEIGHBOR CACHE")
    print("=" * 60)

    if not CATALOG.exists():
        raise FileNotFoundError(
            f"{CATALOG} not found.\n"
            "Run build_star_vectors.py first."
        )

    vectors = np.load(CATALOG)

    print(f"Loaded {len(vectors)} stars")

    tree = cKDTree(vectors)

    print("Searching nearest neighbors...")

    _, indices = tree.query(
        vectors,
        k=NEIGHBORS + 1
    )

    neighbor_cache = {}

    for i in range(len(vectors)):

        # remove the star itself
        neighbor_cache[i] = indices[i][1:].tolist()

    np.save(
        OUTPUT,
        neighbor_cache,
        allow_pickle=True
    )

    print()
    print("Neighbor cache created")
    print(f"Stars           : {len(vectors)}")
    print(f"Neighbors/star  : {NEIGHBORS}")
    print(f"Saved           : {OUTPUT}")


if __name__ == "__main__":
    main()