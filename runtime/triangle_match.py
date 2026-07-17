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
# Angle Between Two Unit Vectors
# ============================================================

def angle_between(v1, v2):
    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)
    return np.arccos(dot)


# ============================================================
# Triangle Descriptor
# ============================================================

def triangle_descriptor(vectors):

    edges = np.array([
        angle_between(vectors[0], vectors[1]),
        angle_between(vectors[0], vectors[2]),
        angle_between(vectors[1], vectors[2]),
    ])

    edges.sort()

    longest = max(edges[-1], 1e-12)

    return (
        float(longest),
        float(edges[-2] / longest),
        float(edges[-3] / longest),
    )


# ============================================================
# Verify Triangle
# ============================================================

def verify_triangle(
    observed_vectors,
    catalog_ids,
    kvector_tol_deg=0.05,
):

    obs_pairs = list(combinations(range(3), 2))

    obs_angles = [

        float(
            np.degrees(
                angle_between(
                    observed_vectors[a],
                    observed_vectors[b],
                )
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
# Triangle Matching
# ============================================================

def triangle_match(
    observed_vectors,
    observed_brightness=None,
    catalog_magnitudes=None,
    edge_tol=0.003,
    ratio_tol=0.02,
    kvector_tol_deg=0.05,
):

    observed_vectors = np.asarray(observed_vectors)

    if len(observed_vectors) != 3:
        raise ValueError(
            "triangle_match() requires exactly three observed stars."
        )

    edge, r1, r2 = triangle_descriptor(observed_vectors)

    candidates = search_triangle(
        edge,
        r1,
        r2,
        edge_tol=edge_tol,
        ratio_tol=ratio_tol,
    )

    results = []

    for candidate in candidates:

        mapping = verify_triangle(
            observed_vectors,
            candidate,
            kvector_tol_deg,
        )

        if mapping is None:
            continue

        brightness = 1.0

        if (
            observed_brightness is not None
            and catalog_magnitudes is not None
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

        results.append({

            "observed_indices": (0, 1, 2),

            "catalog_ids": (
                mapping[0],
                mapping[1],
                mapping[2],
            ),

            "mapping": mapping,

            "brightness_score": float(brightness),

            "geometry_score": 1.0,

        })

    results.sort(
        key=lambda x: x["brightness_score"],
        reverse=True,
    )

    return results


# ============================================================
# Print Results
# ============================================================

def print_triangle_results(results):

    print("\n" + "=" * 70)
    print("TRIANGLE MATCH RESULTS")
    print("=" * 70)

    if len(results) == 0:

        print("No valid triangle matches found.")
        return

    for i, result in enumerate(results, 1):

        print(f"\nCandidate {i}")

        print("Observed :", result["observed_indices"])

        print("Catalog  :", result["catalog_ids"])

        print(
            f"Brightness Score : "
            f"{result['brightness_score']:.3f}"
        )


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("TRIANGLE MATCH MODULE")
    print("=" * 60)

    print("\nModule loaded successfully.")