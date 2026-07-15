# ============================================================
# build_pyramid.py — Step 4b (Pyramid)
#
# Builds the Pyramid database from the FOV-restricted star subset
# produced by preprocessing/filter_catalog.py.
#
# Inputs  (from config.py)
# -------------------------
# CACHE_FOV       — (n,3) unit vectors of stars inside the FOV
# CACHE_FOV_IDX   — (n,)  their row indices into the filtered catalog
#
# Output (from config.py)
# ------------------------
# PYRAMID_DB_FILE — pyramid_db.npz
#
# Stored arrays
# -------------
# largest_edge, ratio1, ratio2, star1, star2, star3, star4
#
# Run after preprocessing/filter_catalog.py. Re-run whenever the
# FOV subset (boresight or FOV angle) changes.
# ============================================================

import sys
from pathlib import Path

import itertools
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import CACHE_FOV, CACHE_FOV_IDX, PYRAMID_DB_FILE


def angle_between(v1, v2):
    """Angular separation between two unit vectors, in radians."""
    dot = np.dot(v1, v2)
    dot = np.clip(dot, -1.0, 1.0)
    return np.arccos(dot)


def build_pyramid():
    print("=" * 45)
    print("STEP 4b: Building Pyramid database")
    print("=" * 45)

    if not CACHE_FOV.exists() or not CACHE_FOV_IDX.exists():
        print(f"ERROR: {CACHE_FOV} / {CACHE_FOV_IDX} not found. "
              f"Run preprocessing/filter_catalog.py first.")
        return False

    vectors = np.load(CACHE_FOV)
    indices = np.load(CACHE_FOV_IDX)

    n = len(vectors)
    print(f"Stars used for Pyramid : {n}")

    if n < 4:
        print("ERROR: Need at least four stars in the FOV subset to "
              "build a Pyramid database.")
        return False

    num_quadruples = n * (n - 1) * (n - 2) * (n - 3) // 24
    print(f"Total pyramids         : {num_quadruples}")

    largest_edge, ratio1, ratio2 = [], [], []
    star1, star2, star3, star4 = [], [], [], []

    count = 0
    for i, j, k, l in itertools.combinations(range(n), 4):

        edges = np.array([
            angle_between(vectors[i], vectors[j]),
            angle_between(vectors[i], vectors[k]),
            angle_between(vectors[i], vectors[l]),
            angle_between(vectors[j], vectors[k]),
            angle_between(vectors[j], vectors[l]),
            angle_between(vectors[k], vectors[l]),
        ], dtype=np.float32)
        edges.sort()

        e6, e5, e4 = edges[-1], edges[-2], edges[-3]

        largest_edge.append(e6)
        ratio1.append(e5 / e6)
        ratio2.append(e4 / e6)

        # Store catalog indices (not FOV-local indices) — runtime code
        # (kvector_search / attitude solve) needs the real catalog row.
        star1.append(indices[i])
        star2.append(indices[j])
        star3.append(indices[k])
        star4.append(indices[l])

        count += 1
        if count % 1000 == 0:
            print(f"  Processed {count}/{num_quadruples}")

    largest_edge = np.array(largest_edge, dtype=np.float32)
    ratio1 = np.array(ratio1, dtype=np.float32)
    ratio2 = np.array(ratio2, dtype=np.float32)

    star1 = np.array(star1, dtype=np.int32)
    star2 = np.array(star2, dtype=np.int32)
    star3 = np.array(star3, dtype=np.int32)
    star4 = np.array(star4, dtype=np.int32)

    # Sort by largest edge — lets pyramid_search.py narrow the scan
    # with a searchsorted() instead of a full linear mask, once you
    # want to speed it up further.
    order = np.argsort(largest_edge)
    largest_edge = largest_edge[order]
    ratio1 = ratio1[order]
    ratio2 = ratio2[order]
    star1 = star1[order]
    star2 = star2[order]
    star3 = star3[order]
    star4 = star4[order]

    PYRAMID_DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        PYRAMID_DB_FILE,
        largest_edge=largest_edge,
        ratio1=ratio1,
        ratio2=ratio2,
        star1=star1,
        star2=star2,
        star3=star3,
        star4=star4,
    )

    print(f"\nSaved: {PYRAMID_DB_FILE}")
    print(f"Pyramids stored: {len(largest_edge)}")
    print("Pyramid database built successfully!\n")
    return True


if __name__ == "__main__":
    build_pyramid()
