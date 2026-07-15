"""
ransac_verify.py

Pipeline

Weighted Voting
        │
RANSAC Verification
        │
Verified Best Candidate
"""

from itertools import combinations

import numpy as np

from runtime.polygon_verify import polygon_residual


# ============================================================
# RANSAC Verification
# ============================================================

def ransac_verify(
    candidates,
    observed_vectors,
    residual_threshold=0.02,
    min_inliers=1,
):
    """
    Verify candidates using geometric consistency.

    Parameters
    ----------
    candidates : list
        Output from weighted_vote().

    observed_vectors : ndarray
        Camera unit vectors.

    residual_threshold : float
        Maximum polygon residual.

    min_inliers : int
        Minimum acceptable inliers.

    Returns
    -------
    dict | None
    """

    if candidates is None:
        return None

    if len(candidates) == 0:
        return None

    best = None
    best_score = -np.inf

    for candidate in candidates:

        obs = candidate["observed_indices"]
        cat = candidate["catalog_ids"]

        residuals = []
        inliers = 0

        # ----------------------------------------------------
        # Triangle
        # ----------------------------------------------------

        if len(obs) == 3:

            residual = polygon_residual(
                observed_vectors,
                obs,
                cat,
            )

            residuals.append(residual)

            if residual <= residual_threshold:
                inliers = 1

        # ----------------------------------------------------
        # Pyramid / Polygon
        # ----------------------------------------------------

        else:

            for subset in combinations(range(len(obs)), 3):

                obs_subset = tuple(obs[i] for i in subset)
                cat_subset = tuple(cat[i] for i in subset)

                residual = polygon_residual(
                    observed_vectors,
                    obs_subset,
                    cat_subset,
                )

                residuals.append(residual)

                if residual <= residual_threshold:
                    inliers += 1

        mean_residual = float(np.mean(residuals))

        candidate["mean_residual"] = mean_residual
        candidate["inliers"] = inliers

        # ----------------------------------------------------
        # Final RANSAC score
        # ----------------------------------------------------

        geometry = candidate.get("geometry_score", 1.0)
        brightness = candidate.get("brightness_similarity", 1.0)
        vote = candidate.get("normalized_vote", 1.0)

        score = (
            0.40 * vote +
            0.30 * geometry +
            0.20 * brightness +
            0.10 * (inliers / max(1, len(residuals)))
        )

        candidate["ransac_score"] = float(score)

        if (
            inliers >= min_inliers
            and score > best_score
        ):
            best_score = score
            best = candidate

    return best


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("RANSAC VERIFICATION")
    print("=" * 60)
    print()
    print("Module loaded successfully.")