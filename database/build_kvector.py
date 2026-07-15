# ============================================================
# build_kvector.py — Step 4
#
# Builds Mortari's K-vector index from the FOV star subset.
#
# Pipeline
#
# FOV Stars
#     │
# Pairwise Angles
#     │
# Sort Angles
#     │
# Mortari K-vector
#     │
# Runtime Search
# ============================================================

import sys
from pathlib import Path
import os

import numpy as np
import pandas as pd

# ------------------------------------------------------------
# Project root
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    CACHE_FOV,
    CACHE_FOV_IDX,
    KVECTOR_FILE,
    INDEX_FILE,
    THIN_FILE,
    K_ARRAY_FILE,
    M_FILE,
    Q_FILE,
)


def build_kvector():

    print("=" * 50)
    print("STEP 4 : BUILDING K-VECTOR")
    print("=" * 50)

    # --------------------------------------------------------
    # Check files
    # --------------------------------------------------------

    if not CACHE_FOV.exists():
        print("ERROR:", CACHE_FOV, "not found.")
        return False

    if not CACHE_FOV_IDX.exists():
        print("ERROR:", CACHE_FOV_IDX, "not found.")
        return False

    # --------------------------------------------------------
    # Load data
    # --------------------------------------------------------

    vectors = np.load(CACHE_FOV)
    indices = np.load(CACHE_FOV_IDX)

    catalog = pd.read_csv(THIN_FILE)

    if "designation" in catalog.columns:
        star_names = catalog["designation"].values
    else:
        star_names = np.arange(len(catalog))

    n = len(vectors)

    print(f"FOV Stars        : {n}")

    if n < 2:
        print("Need at least two stars.")
        return False

    total_pairs = n * (n - 1) // 2

    print(f"Star Pairs       : {total_pairs}")

    # --------------------------------------------------------
    # Compute all pair angles
    # --------------------------------------------------------

    angles = []
    pairs = []

    print("\nComputing pairwise angles...\n")

    counter = 0

    for i in range(n):

        for j in range(i + 1, n):

            dot = np.dot(vectors[i], vectors[j])
            dot = np.clip(dot, -1.0, 1.0)

            angle = np.arccos(dot)

            angles.append(angle)

            pairs.append((
                int(indices[i]),
                int(indices[j]),
                str(star_names[indices[i]]),
                str(star_names[indices[j]])
            ))

            counter += 1

            if counter % 1000 == 0:
                print(f"Computed {counter}/{total_pairs}")

    angles = np.asarray(angles, dtype=np.float64)
    pairs = np.asarray(pairs, dtype=object)

    # --------------------------------------------------------
    # Sort by angle
    # --------------------------------------------------------

    order = np.argsort(angles)

    angles = angles[order]
    pairs = pairs[order]

    # --------------------------------------------------------
    # Mortari K-vector
    # --------------------------------------------------------

    epsilon = np.radians(0.1)

    z0 = angles[0]
    zn = angles[-1]

    m = (zn - z0 + 2 * epsilon) / (len(angles) - 1)
    q = z0 - epsilon - m

    k = np.zeros(len(angles) + 1, dtype=np.int32)

    for j in range(len(k)):

        value = q + j * m

        k[j] = np.searchsorted(
            angles,
            value,
            side="left"
        )

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    KVECTOR_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    np.save(KVECTOR_FILE, pairs)
    np.save(INDEX_FILE, angles)
    np.save(K_ARRAY_FILE, k)
    np.save(M_FILE, np.array(m))
    np.save(Q_FILE, np.array(q))

    print("\n========================================")

    print("K-vector successfully built")

    print("Pairs :", len(pairs))

    print("Saved")

    print(KVECTOR_FILE)
    print(INDEX_FILE)
    print(K_ARRAY_FILE)
    print(M_FILE)
    print(Q_FILE)

    print("========================================\n")

    return True


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

if __name__ == "__main__":

    build_kvector()