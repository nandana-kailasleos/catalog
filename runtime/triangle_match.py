# ============================================================
# triangle_match.py
#
# Triangle-Based Star Identification
#
# Pipeline
#
# Triangle Search
#        │
# K-vector Verification
#        │
# Brightness Verification
#        │
# Candidate Ranking
#        │
# Final Star IDs
# ============================================================

import sys
from pathlib import Path
from itertools import combinations, permutations

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.triangle_search import search_triangle
from runtime.kvector_search import search_angle
from simulator.brightness_match import brightness_score


# ============================================================
# Angle Between Unit Vectors
# ============================================================

def angle_between(v1, v2):
    """
    Compute angular separation between two unit vectors.
    """

    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)

    return np.arccos(dot)


# ============================================================
# Triangle Descriptor
# ============================================================

def triangle_descriptor(vectors):
    """
    Compute the triangle descriptor used by the triangle database.

    Returns
    -------
    largest_edge
    ratio1 = second_largest / largest
    ratio2 = smallest / largest
    """

    edges = np.array([

        angle_between(vectors[0], vectors[1]),

        angle_between(vectors[0], vectors[2]),

        angle_between(vectors[1], vectors[2])

    ], dtype=np.float64)

    edges.sort()

    largest = max(edges[2], 1e-12)

    return (

        float(largest),

        float(edges[1] / largest),

        float(edges[0] / largest)

    )


# ============================================================
# Triangle Verification
# ============================================================

def verify_triangle(
        observed_vectors,
        catalog_ids,
        kvector_tol_deg=0.05,
):
    """
    Verify one candidate triangle using K-vector search.
    """

    obs_pairs = list(combinations(range(3), 2))

    obs_angles = [

        np.degrees(

            angle_between(
                observed_vectors[a],
                observed_vectors[b]
            )

        )

        for a, b in obs_pairs

    ]

    for perm in permutations(catalog_ids):

        valid = True

        for (a, b), obs_angle in zip(obs_pairs, obs_angles):

            matches = search_angle(
                obs_angle,
                tolerance_deg=kvector_tol_deg,
            )

            found = any(

                {m[0], m[1]} == {perm[a], perm[b]}

                for m in matches

            )

            if not found:

                valid = False
                break

        if valid:

            return {

                0: perm[0],
                1: perm[1],
                2: perm[2],

            }

    return None


# ============================================================
# Triangle Match
# ============================================================

def triangle_match(
        observed_vectors,
        observed_brightness=None,
        catalog_magnitudes=None,
        edge_tol=0.003,
        ratio_tol=0.02,
        kvector_tol_deg=0.05,
):
    """
    Triangle-based star identification.

    Pipeline
    --------

    Observed Triangle
            │
    Triangle Search
            │
    K-vector Verification
            │
    Brightness Verification
            │
    Candidate Ranking
            │
    Final Star IDs

    Returns
    -------
    Ranked list of verified candidates.
    """

    if observed_vectors is None:
        return []

    if len(observed_vectors) != 3:

        raise ValueError(
            "triangle_match() requires exactly three observed stars."
        )

    print("=" * 60)
    print("TRIANGLE IDENTIFICATION")
    print("=" * 60)

    edge, r1, r2 = triangle_descriptor(observed_vectors)

    candidates = search_triangle(

        edge,

        r1,

        r2,

        edge_tol=edge_tol,

        ratio_tol=ratio_tol,

    )

    print(f"Triangle Search Candidates : {len(candidates)}")

    confirmed = []

    for candidate in candidates:

        mapping = verify_triangle(

            observed_vectors,

            candidate,

            kvector_tol_deg,

        )

        if mapping is None:
            continue

        brightness = 1.0

        # ----------------------------------------------------
        # Brightness Verification
        # ----------------------------------------------------

        if (

            observed_brightness is not None

            and

            catalog_magnitudes is not None

        ):

            mags = np.array([

                catalog_magnitudes[mapping[0]],

                catalog_magnitudes[mapping[1]],

                catalog_magnitudes[mapping[2]],

            ])

            brightness = brightness_score(

                observed_brightness,

                mags,

            )

        confirmed.append({

            "observed_indices": (0, 1, 2),

            "catalog_ids": (

                mapping[0],

                mapping[1],

                mapping[2],

            ),

            "mapping": mapping,

            "brightness_score": float(brightness),

        })

    confirmed.sort(

        key=lambda x: x["brightness_score"],

        reverse=True,

    )

    print(f"Verified Triangle Matches : {len(confirmed)}")

    return confirmed


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("TRIANGLE MATCH MODULE")
    print("=" * 60)

    print("Pipeline")
    print()

    print("Triangle Search")
    print("      │")
    print("K-vector Verification")
    print("      │")
    print("Brightness Verification")
    print("      │")
    print("Candidate Ranking")
    print("      │")
    print("Final Star IDs")