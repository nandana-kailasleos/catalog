import sys
from pathlib import Path
from itertools import combinations, permutations

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.triangle_match import triangle_match
from runtime.pyramid_search import search_pyramid
from runtime.kvector_search import search_angle


# ----------------------------------------------------------
# Angle between vectors
# ----------------------------------------------------------

def angle_between(v1, v2):
    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)
    return np.arccos(dot)


# ----------------------------------------------------------
# Pyramid Descriptor
# ----------------------------------------------------------

def pyramid_descriptor(vectors, quad):

    i, j, k, l = quad

    edges = np.array([
        angle_between(vectors[i], vectors[j]),
        angle_between(vectors[i], vectors[k]),
        angle_between(vectors[i], vectors[l]),
        angle_between(vectors[j], vectors[k]),
        angle_between(vectors[j], vectors[l]),
        angle_between(vectors[k], vectors[l]),
    ])

    edges.sort()

    e6 = edges[-1]
    e5 = edges[-2]
    e4 = edges[-3]

    return float(e6), float(e5 / e6), float(e4 / e6)


# ----------------------------------------------------------
# Verify Quadruple
# ----------------------------------------------------------

def verify_quadruple(
    observed_vectors,
    quad,
    catalog_ids,
    kvector_tol_deg=0.05,
):

    obs_idx = list(quad)

    obs_pairs = list(combinations(range(4), 2))

    obs_angles_deg = [

        float(
            np.degrees(
                angle_between(
                    observed_vectors[obs_idx[a]],
                    observed_vectors[obs_idx[b]]
                )
            )
        )

        for a, b in obs_pairs

    ]

    for perm in permutations(catalog_ids):

        valid = True

        for (a, b), obs_angle in zip(obs_pairs, obs_angles_deg):

            cat_a = perm[a]
            cat_b = perm[b]

            matches = search_angle(
                obs_angle,
                tolerance_deg=kvector_tol_deg
            )

            confirmed = any(

                {m[0], m[1]} == {cat_a, cat_b}

                for m in matches

            )

            if not confirmed:

                valid = False
                break

        if valid:

            return {

                obs_idx[0]: perm[0],
                obs_idx[1]: perm[1],
                obs_idx[2]: perm[2],
                obs_idx[3]: perm[3],

            }

    return None


# ----------------------------------------------------------
# Star Identification
# ----------------------------------------------------------

def identify_stars(
    observed_vectors,
    edge_tol=0.003,
    ratio_tol=0.02,
    kvector_tol_deg=0.05,
):

    n = len(observed_vectors)

    # -----------------------------------------
    # Need at least 3 stars
    # -----------------------------------------

    if n < 3:

        raise ValueError(
            "At least three observed stars are required."
        )

    # -----------------------------------------
    # Triangle Mode
    # -----------------------------------------

    if n == 3:

        result = triangle_match(observed_vectors)

        if result is None:
            return []

        return [result]

    # -----------------------------------------
    # Pyramid Mode
    # -----------------------------------------

    results = []

    for quad in combinations(range(n), 4):

        edge, r1, r2 = pyramid_descriptor(
            observed_vectors,
            quad
        )

        candidates = search_pyramid(
            edge,
            r1,
            r2,
            edge_tol=edge_tol,
            ratio_tol=ratio_tol,
        )

        confirmed = []

        for candidate in candidates:

            mapping = verify_quadruple(

                observed_vectors,
                quad,
                candidate,
                kvector_tol_deg,

            )

            if mapping is not None:

                confirmed.append(mapping)

        unique = []

        seen = set()

        for mapping in confirmed:

            key = tuple(sorted(mapping.items()))

            if key not in seen:

                seen.add(key)

                unique.append(mapping)

        if len(unique) == 1:

            mapping = unique[0]

            results.append({

                "observed_indices": quad,

                "catalog_ids":

                    tuple(mapping[i] for i in quad),

                "mapping": mapping,

            })

    return results


# ----------------------------------------------------------
# Self Test
# ----------------------------------------------------------

if __name__ == "__main__":

    from config import CACHE_FOV, CACHE_FOV_IDX

    fov_vectors = np.load(CACHE_FOV)
    fov_indices = np.load(CACHE_FOV_IDX)

    print("=" * 60)
    print("IDENTIFY SELF TEST")
    print("=" * 60)

    print()

    print("Observed Stars :", len(fov_vectors))

    results = identify_stars(fov_vectors)

    print("Candidates :", len(results))

    for r in results[:5]:

        print()

        print("Observed :", r["observed_indices"])

        print("Catalog  :", r["catalog_ids"])