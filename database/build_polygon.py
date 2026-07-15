# ============================================================
# build_polygon.py
#
# Polygon Database Builder
# ============================================================

from pathlib import Path
from itertools import combinations

import numpy as np

ROOT = Path(__file__).resolve().parent.parent

VECTORS_FILE = ROOT / "database" / "stars_vectors.npy"
NEIGHBOR_FILE = ROOT / "database" / "neighbor_cache.npy"
OUTPUT_FILE = ROOT / "database" / "polygon_database.npz"


# ============================================================
# Geometry Functions
# ============================================================

def angle_between(v1, v2):
    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)
    return np.arccos(dot)


def polygon_descriptor_extended(vectors):
    """
    Polygon descriptor:
    Six sorted angular separations.
    """

    edges = []

    for i, j in combinations(range(4), 2):
        edges.append(
            angle_between(
                vectors[i],
                vectors[j]
            )
        )

    edges = np.sort(edges)

    return edges.astype(np.float32)


# ============================================================
# Main
# ============================================================

def main():

    print("=" * 60)
    print("BUILDING POLYGON DATABASE")
    print("=" * 60)

    if not VECTORS_FILE.exists():
        raise FileNotFoundError(
            f"{VECTORS_FILE} not found."
        )

    if not NEIGHBOR_FILE.exists():
        raise FileNotFoundError(
            f"{NEIGHBOR_FILE} not found."
        )

    print("Loading star vectors...")

    vectors = np.load(VECTORS_FILE)

    print(f"Stars loaded : {len(vectors)}")

    print("Loading neighbor cache...")

    neighbor_cache = np.load(
        NEIGHBOR_FILE,
        allow_pickle=True
    ).item()

    polygon_ids = []
    polygon_descriptors = []

    seen = set()

    print("Generating polygons...\n")

    total = len(neighbor_cache)

    for count, (center, neighbors) in enumerate(neighbor_cache.items(), 1):

        neighbors = neighbors[:8]

        for a, b, c in combinations(neighbors, 3):

            poly = tuple(sorted((center, a, b, c)))

            if poly in seen:
                continue

            seen.add(poly)

            descriptor = polygon_descriptor_extended(
                vectors[[center, a, b, c]]
            )

            # -------------------------------------------------
            # NO FILTERS
            # (They were rejecting every polygon.)
            # -------------------------------------------------

            polygon_ids.append(poly)
            polygon_descriptors.append(descriptor)

        if count % 1000 == 0:
            print(f"{count}/{total} stars processed...")

    polygon_ids = np.asarray(
        polygon_ids,
        dtype=np.int32
    )

    polygon_descriptors = np.asarray(
        polygon_descriptors,
        dtype=np.float32
    )

    print("\nSaving database...")

    np.savez_compressed(
        OUTPUT_FILE,
        polygon_ids=polygon_ids,
        polygon_descriptors=polygon_descriptors
    )

    print("\n================================================")
    print("POLYGON DATABASE COMPLETE")
    print("================================================")
    print(f"Polygons Stored : {len(polygon_ids)}")
    print(f"Descriptor Shape: {polygon_descriptors.shape}")
    print(f"Saved To        : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()