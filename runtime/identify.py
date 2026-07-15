# ============================================================
# identify.py — Candidate Star IDs
#
# Combines Pyramid Search and K-vector Search into the pipeline's
# "Candidate Star IDs" stage:
#
#   Pyramid Search -> K-vector Search -> Candidate Star IDs
#
# Pyramid Search gives a coarse, UNORDERED set of 4 catalog stars
# that match an observed quadruple's shape descriptor. On its own it
# can be ambiguous (multiple catalog quadruples pass the descriptor
# tolerance). This module resolves WHICH observed star maps to WHICH
# catalog star, by checking every one of the 6 pairwise angles in the
# quadruple against the K-vector index individually — a much tighter
# per-edge tolerance than the pyramid descriptor uses. Only a
# permutation where all 6 edges are independently confirmed by
# K-vector Search is accepted.
# ============================================================

import sys
from pathlib import Path
from itertools import combinations, permutations

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.pyramid_search import search_pyramid
from runtime.kvector_search import search_angle


def angle_between(v1, v2):
    """Angular separation between two unit vectors, in radians."""
    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)
    return np.arccos(dot)


def pyramid_descriptor(vectors, quad):
    """
    Compute the (largest_edge, ratio1, ratio2) descriptor for a
    quadruple, exactly as database/build_pyramid.py does.

    quad : tuple of 4 local indices into `vectors`
    """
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
    e6, e5, e4 = edges[-1], edges[-2], edges[-3]
    return float(e6), float(e5 / e6), float(e4 / e6)


def verify_quadruple(observed_vectors, quad, catalog_ids, kvector_tol_deg=0.05):
    """
    Given 4 observed stars (quad = local indices into observed_vectors)
    and one candidate set of 4 catalog star indices from Pyramid Search,
    find the permutation mapping observed -> catalog stars such that
    ALL 6 pairwise angles are independently confirmed by K-vector Search.

    Returns
    -------
    dict {local_observed_index: catalog_star_id} if a fully-confirmed
    permutation exists, else None.
    """
    obs_idx = list(quad)
    obs_pairs = list(combinations(range(4), 2))  # index positions within obs_idx

    obs_angles_deg = [
        float(np.degrees(angle_between(observed_vectors[obs_idx[a]],
                                        observed_vectors[obs_idx[b]])))
        for a, b in obs_pairs
    ]

    for perm in permutations(catalog_ids):
        all_confirmed = True

        for (a, b), obs_ang in zip(obs_pairs, obs_angles_deg):
            cat_a, cat_b = perm[a], perm[b]

            matches = search_angle(obs_ang, tolerance_deg=kvector_tol_deg)
            pair_confirmed = any({m[0], m[1]} == {cat_a, cat_b} for m in matches)

            if not pair_confirmed:
                all_confirmed = False
                break

        if all_confirmed:
            return {obs_idx[a]: perm[a] for a in range(4)}

    return None


def identify_stars(observed_vectors, edge_tol=0.003, ratio_tol=0.02,
                    kvector_tol_deg=0.05):
    """
    Full Pyramid Search -> K-vector Search -> Candidate Star IDs stage.

    Parameters
    ----------
    observed_vectors : (n, 3) array of observed unit vectors (camera
        frame), n >= 4 — output of preprocessing.unit_vectors
    edge_tol, ratio_tol : Pyramid Search tolerances (see runtime.pyramid_search)
    kvector_tol_deg : per-edge angle tolerance for K-vector confirmation.
        Tighter than the pyramid tolerance on purpose — this is the
        disambiguation step.

    Returns
    -------
    List of dicts, one per observed 4-star subset that resolved to
    EXACTLY ONE fully K-vector-confirmed catalog quadruple:
        {
          "observed_indices": (i, j, k, l),
          "catalog_ids": (c_i, c_j, c_k, c_l),   # aligned to observed_indices
          "mapping": {i: c_i, j: c_j, k: c_k, l: c_l},
        }
    Subsets with zero or multiple confirmed candidates are left out —
    that ambiguity is exactly what Polygon Verification / Residual
    Verification (next pipeline stages) exist to resolve.
    """
    n = len(observed_vectors)
    if n < 4:
        raise ValueError(
            "identify_stars() needs at least 4 observed stars. "
            "Use Triangle Search for a 3-star frame."
        )

    results = []

    for quad in combinations(range(n), 4):
        edge, r1, r2 = pyramid_descriptor(observed_vectors, quad)
        candidates = search_pyramid(edge, r1, r2, edge_tol=edge_tol, ratio_tol=ratio_tol)

        confirmed = []
        for cand in candidates:
            mapping = verify_quadruple(observed_vectors, quad, cand, kvector_tol_deg)
            if mapping is not None:
                confirmed.append(mapping)

        # De-duplicate identical mappings (a permutation can be found
        # more than once if search_pyramid returns overlapping candidates)
        unique_confirmed = []
        seen = set()
        for m in confirmed:
            key = tuple(sorted(m.items()))
            if key not in seen:
                seen.add(key)
                unique_confirmed.append(m)

        if len(unique_confirmed) == 1:
            mapping = unique_confirmed[0]
            results.append({
                "observed_indices": quad,
                "catalog_ids": tuple(mapping[i] for i in quad),
                "mapping": mapping,
            })

    return results


if __name__ == "__main__":
    # Self-test: pull a KNOWN quadruple straight out of the FOV catalog
    # subset, treat it as "observed" input, and confirm identify_stars()
    # recovers the exact same catalog star IDs.
    import sys as _sys
    from config import CACHE_FOV, CACHE_FOV_IDX

    if not CACHE_FOV.exists():
        print(f"ERROR: {CACHE_FOV} not found. Run preprocessing/filter_catalog.py "
              f"and database/build_pyramid.py and database/build_kvector.py first.")
        _sys.exit(1)

    fov_vectors = np.load(CACHE_FOV)
    fov_indices = np.load(CACHE_FOV_IDX)

    if len(fov_vectors) < 4:
        print("ERROR: fewer than 4 stars in the FOV cache.")
        _sys.exit(1)

    # Take the first 4 FOV stars as our synthetic "observed" frame —
    # angles are frame-independent so this is a valid test even though
    # these are catalog vectors, not real camera-frame vectors.
    quad_local = (0, 1, 2, 3)
    true_catalog_ids = tuple(int(fov_indices[i]) for i in quad_local)
    observed_vectors = fov_vectors  # use the whole FOV set as the "frame"

    print("Ground truth catalog IDs for observed quad:", true_catalog_ids)
    print(f"Running identify_stars() on {len(observed_vectors)} observed stars...\n")

    results = identify_stars(observed_vectors)

    print(f"Confirmed candidate quadruples: {len(results)}\n")
    found = False
    for r in results:
        match = set(r["catalog_ids"]) == set(true_catalog_ids)
        if r["observed_indices"] == quad_local:
            found = True
            print(f"  observed {r['observed_indices']} -> catalog {r['catalog_ids']}"
                  f"  {'CORRECT' if match else 'MISMATCH'}")

    if not found:
        print("  (target quad not uniquely confirmed at these tolerances)")

    print(f"\nTotal unique confirmed quadruples across all subsets: {len(results)}")