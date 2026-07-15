# ============================================================
# build_triangle.py — Step 4a (Triangle)
#
# Builds the Triangle database from the FOV-restricted star subset
# produced by preprocessing/filter_catalog.py.
#
# Inputs
# ------
# CACHE_FOV
# CACHE_FOV_IDX
#
# Output
# ------
# TRIANGLE_DB_FILE
#
# Stored arrays
# -------------
# largest_edge
# ratio1
# ratio2
# star1
# star2
# star3
# ============================================================

import sys
from pathlib import Path
import itertools
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    CACHE_FOV,
    CACHE_FOV_IDX,
    TRIANGLE_DB_FILE
)


def angle_between(v1, v2):
    """Angular separation between two unit vectors (radians)."""
    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)
    return np.arccos(dot)


def build_triangle():

    print("=" * 45)
    print("STEP 4a : Building Triangle Database")
    print("=" * 45)

    if not CACHE_FOV.exists() or not CACHE_FOV_IDX.exists():
        print("ERROR: Run preprocessing/filter_catalog.py first.")
        return False

    vectors = np.load(CACHE_FOV)
    indices = np.load(CACHE_FOV_IDX)

    n = len(vectors)

    print(f"Stars used : {n}")

    if n < 3:
        print("ERROR: Need at least 3 stars.")
        return False

    total = n * (n - 1) * (n - 2) // 6

    print(f"Triangles : {total}")

    largest_edge = []
    ratio1 = []
    ratio2 = []

    star1 = []
    star2 = []
    star3 = []

    count = 0

    for i, j, k in itertools.combinations(range(n), 3):

        edges = np.array([
            angle_between(vectors[i], vectors[j]),
            angle_between(vectors[i], vectors[k]),
            angle_between(vectors[j], vectors[k]),
        ], dtype=np.float32)

        edges.sort()

        e3 = edges[2]
        e2 = edges[1]
        e1 = edges[0]

        largest_edge.append(e3)
        ratio1.append(e2 / e3)
        ratio2.append(e1 / e3)

        star1.append(indices[i])
        star2.append(indices[j])
        star3.append(indices[k])

        count += 1

        if count % 1000 == 0:
            print(f"Processed {count}/{total}")

    largest_edge = np.asarray(largest_edge, dtype=np.float32)
    ratio1 = np.asarray(ratio1, dtype=np.float32)
    ratio2 = np.asarray(ratio2, dtype=np.float32)

    star1 = np.asarray(star1, dtype=np.int32)
    star2 = np.asarray(star2, dtype=np.int32)
    star3 = np.asarray(star3, dtype=np.int32)

    order = np.argsort(largest_edge)

    np.savez_compressed(
        TRIANGLE_DB_FILE,

        largest_edge=largest_edge[order],
        ratio1=ratio1[order],
        ratio2=ratio2[order],

        star1=star1[order],
        star2=star2[order],
        star3=star3[order],
    )

    print(f"\nSaved : {TRIANGLE_DB_FILE}")
    print(f"Triangles stored : {len(largest_edge)}")
    print("Triangle database built successfully.\n")

    return True


if __name__ == "__main__":
    build_triangle()