"""
polygon_verify.py

Polygon Verification

Pipeline

Candidate Star IDs
        │
Polygon Residual Verification
        │
Brightness Verification
        │
Combined Scoring
        │
Verified Candidates
"""

from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd


# ============================================================
# Project Paths
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

CATALOG_FILE = ROOT / "catalog" / "filtered_catalog.csv"
VECTOR_FILE = ROOT / "database" / "stars_vectors.npy"


# ============================================================
# Load Catalog
# ============================================================

print("=" * 60)
print("Loading Polygon Verification Resources")
print("=" * 60)

CATALOG_VECTORS = np.load(VECTOR_FILE)

CATALOG = pd.read_csv(CATALOG_FILE)

print(f"Catalog Stars : {len(CATALOG)}")


# ============================================================
# Find Magnitude Column
# ============================================================

MAG_COLUMN = None

for col in [

    "k_m",

    "Kmag",

    "Vmag",

    "mag",

    "Magnitude",

]:

    if col in CATALOG.columns:

        MAG_COLUMN = col

        break

if MAG_COLUMN is None:

    raise RuntimeError(

        "Magnitude column not found in filtered_catalog.csv"

    )

print(f"Magnitude Column : {MAG_COLUMN}")


# ============================================================
# Geometry Utilities
# ============================================================

def angle_between(v1, v2):
    """
    Angular separation between two unit vectors.

    Returns
    -------
    degrees
    """

    dot = np.clip(

        np.dot(v1, v2),

        -1.0,

        1.0,

    )

    return np.degrees(

        np.arccos(dot)

    )


# ============================================================
# Compute All Pairwise Angles
# ============================================================

def compute_polygon_angles(vectors):
    """
    Computes every pairwise angle inside a polygon.

    Works for

    • Triangle
    • Pyramid
    • Larger polygons
    """

    angles = []

    for i, j in combinations(

        range(len(vectors)),

        2,

    ):

        angles.append(

            angle_between(

                vectors[i],

                vectors[j],

            )

        )

    return np.asarray(

        angles,

        dtype=np.float64,

    )


# ============================================================
# Polygon Residual
# ============================================================

def polygon_residual(

    observed_vectors,

    observed_indices,

    catalog_ids,

):
    """
    Compute RMS geometric error between

    observed polygon

    and

    catalog polygon.
    """

    obs_vectors = np.asarray([

        observed_vectors[i]

        for i in observed_indices

    ])

    cat_vectors = np.asarray([

        CATALOG_VECTORS[i]

        for i in catalog_ids

    ])

    obs_angles = compute_polygon_angles(

        obs_vectors

    )

    cat_angles = compute_polygon_angles(

        cat_vectors

    )

    residual = np.sqrt(

        np.mean(

            (obs_angles - cat_angles) ** 2

        )

    )

    return float(residual)
# ============================================================
# Brightness Verification
# ============================================================

def brightness_similarity(
    candidate,
    centroids=None,
):
    """
    Compare observed brightness ranking with
    catalog magnitude ranking.

    Returns
    -------
    score between 0 and 1
    """

    if centroids is None:
        return 1.0

    observed_flux = []

    for idx in candidate["observed_indices"]:

        star = centroids[idx]

        if isinstance(star, dict):

            observed_flux.append(

                star.get("flux", 0.0)

            )

        else:

            observed_flux.append(

                getattr(star, "flux", 0.0)

            )

    observed_flux = np.asarray(
        observed_flux,
        dtype=np.float64,
    )

    # --------------------------------------------------------
    # Brightest star first
    # --------------------------------------------------------

    observed_rank = np.argsort(
        -observed_flux
    )

    catalog_mag = np.asarray(

        [

            CATALOG.iloc[i][MAG_COLUMN]

            for i in candidate["catalog_ids"]

        ],

        dtype=np.float64,

    )

    # Smaller magnitude = brighter star

    catalog_rank = np.argsort(
        catalog_mag
    )

    agreement = np.sum(

        observed_rank == catalog_rank

    )

    similarity = agreement / len(observed_rank)

    similarity = np.clip(
        similarity,
        0.0,
        1.0,
    )

    return float(similarity)


# ============================================================
# Candidate Verification
# ============================================================

def verify_candidates(

    candidates,

    observed_vectors,

    centroids=None,

    residual_threshold=0.05,

):
    """
    Verify every candidate returned by
    Triangle Match or Identify.py

    Returns
    -------
    verified candidate list
    """

    if candidates is None:

        return []

    verified = []

    for candidate in candidates:

        residual = polygon_residual(

            observed_vectors,

            candidate["observed_indices"],

            candidate["catalog_ids"],

        )

        # ---------------------------------------------
        # Reject poor geometry
        # ---------------------------------------------

        if residual > residual_threshold:

            continue

        geometry_score = 1.0 / (

            1.0 + residual

        )

        brightness_score = brightness_similarity(

            candidate,

            centroids,

        )

        combined_score = (

            0.70 * geometry_score

            +

            0.30 * brightness_score

        )

        result = candidate.copy()

        result["residual"] = float(residual)

        result["geometry_score"] = float(

            geometry_score

        )

        result["brightness_score"] = float(

            brightness_score

        )

        result["combined_score"] = float(

            combined_score

        )

        verified.append(result)

    # ----------------------------------------------------
    # Highest score first
    # ----------------------------------------------------

    verified.sort(

        key=lambda x: x["combined_score"],

        reverse=True,

    )

    return verified
# ============================================================
# Best Candidate
# ============================================================

def best_candidate(verified_candidates):
    """
    Return the highest-ranked verified candidate.

    Parameters
    ----------
    verified_candidates : list

    Returns
    -------
    dict or None
    """

    if not verified_candidates:
        return None

    return verified_candidates[0]


# ============================================================
# Print Candidate Table
# ============================================================

def print_candidate_scores(verified_candidates):
    """
    Display verification results in a readable table.
    """

    print()
    print("=" * 90)
    print("POLYGON VERIFICATION RESULTS")
    print("=" * 90)

    if len(verified_candidates) == 0:

        print("No verified candidates found.")

        return

    print(
        f"{'No':<4}"
        f"{'Residual':>12}"
        f"{'Geometry':>12}"
        f"{'Brightness':>14}"
        f"{'Combined':>12}"
    )

    print("-" * 90)

    for i, candidate in enumerate(
        verified_candidates,
        1,
    ):

        print(

            f"{i:<4}"

            f"{candidate['residual']:>12.6f}"

            f"{candidate['geometry_score']:>12.3f}"

            f"{candidate['brightness_score']:>14.3f}"

            f"{candidate['combined_score']:>12.3f}"

        )

    print("=" * 90)


# ============================================================
# Statistics
# ============================================================

def verification_statistics(verified_candidates):
    """
    Compute verification statistics.
    """

    if len(verified_candidates) == 0:

        return {

            "count": 0,

            "best_score": 0.0,

            "average_score": 0.0,

            "average_residual": 0.0,

        }

    scores = np.array(

        [

            c["combined_score"]

            for c in verified_candidates

        ]

    )

    residuals = np.array(

        [

            c["residual"]

            for c in verified_candidates

        ]

    )

    return {

        "count": len(verified_candidates),

        "best_score": float(scores.max()),

        "average_score": float(scores.mean()),

        "average_residual": float(residuals.mean()),

    }


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("POLYGON VERIFICATION MODULE")
    print("=" * 60)

    print()

    print("Resources Loaded Successfully")

    print(f"Catalog Stars : {len(CATALOG_VECTORS)}")

    print(f"Magnitude Column : {MAG_COLUMN}")

    print()

    print("Functions Available")

    print("------------------------------")

    print("✓ polygon_residual()")

    print("✓ brightness_similarity()")

    print("✓ verify_candidates()")

    print("✓ best_candidate()")

    print("✓ print_candidate_scores()")

    print("✓ verification_statistics()")

    print()

    print("Module Ready.")