"""
vote.py

Weighted Voting

Pipeline

Verified Candidates
        │
Geometry Score
        │
Brightness Similarity
        │
Combined Score
        │
Weighted Voting
        │
Best Candidate
"""

import numpy as np


# ============================================================
# Weighted Voting
# ============================================================

def weighted_vote(
    verified_candidates,
    geometry_weight=0.70,
    brightness_weight=0.30,
):
    """
    Perform weighted voting among verified candidates.

    Parameters
    ----------
    verified_candidates : list

    geometry_weight : float

    brightness_weight : float

    Returns
    -------
    best_candidate
    """

    if verified_candidates is None:
        return None

    if len(verified_candidates) == 0:
        return None

    vote_scores = []

    # --------------------------------------------------------
    # Compute vote score
    # --------------------------------------------------------

    for candidate in verified_candidates:

        geometry = candidate.get(

            "geometry_score",

            1.0 / (1.0 + candidate.get("residual", 0.0))

        )

        brightness = candidate.get(

            "brightness_score",

            candidate.get("brightness_similarity", 1.0)

        )

        combined = (

            geometry_weight * geometry

            +

            brightness_weight * brightness

        )

        candidate["combined_score"] = float(combined)

        vote_scores.append(combined)

    vote_scores = np.asarray(
        vote_scores,
        dtype=np.float64,
    )

    # --------------------------------------------------------
    # Normalize
    # --------------------------------------------------------

    total = vote_scores.sum()

    if total <= 0:

        vote_scores[:] = 1.0 / len(vote_scores)

    else:

        vote_scores /= total

    # --------------------------------------------------------
    # Store normalized vote
    # --------------------------------------------------------

    for candidate, score in zip(

        verified_candidates,

        vote_scores,

    ):

        candidate["normalized_vote"] = float(score)

    # --------------------------------------------------------
    # Rank candidates
    # --------------------------------------------------------

    verified_candidates.sort(

        key=lambda c: c["normalized_vote"],

        reverse=True,

    )

    return verified_candidates[0]


# ============================================================
# Statistics
# ============================================================

def vote_statistics(
    verified_candidates,
):
    """
    Compute voting statistics.
    """

    if verified_candidates is None:

        return {}

    if len(verified_candidates) == 0:

        return {}

    votes = np.array([

        c["normalized_vote"]

        for c in verified_candidates

    ])

    scores = np.array([

        c["combined_score"]

        for c in verified_candidates

    ])

    return {

        "num_candidates": len(verified_candidates),

        "best_vote": float(votes.max()),

        "average_vote": float(votes.mean()),

        "best_score": float(scores.max()),

        "average_score": float(scores.mean()),

    }


# ============================================================
# Print Results
# ============================================================

def print_votes(
    verified_candidates,
):
    """
    Display weighted voting results.
    """

    print()

    print("=" * 90)

    print("WEIGHTED VOTING RESULTS")

    print("=" * 90)

    if len(verified_candidates) == 0:

        print("No candidates.")

        return

    print(

        f"{'No':<4}"

        f"{'Geometry':>12}"

        f"{'Brightness':>14}"

        f"{'Combined':>12}"

        f"{'Vote':>12}"

    )

    print("-" * 90)

    for i, candidate in enumerate(

        verified_candidates,

        1,

    ):

        print(

            f"{i:<4}"

            f"{candidate['geometry_score']:>12.3f}"

            f"{candidate.get('brightness_score', candidate.get('brightness_similarity',1.0)):>14.3f}"

            f"{candidate['combined_score']:>12.3f}"

            f"{candidate['normalized_vote']:>12.3f}"

        )

    print("=" * 90)


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print("WEIGHTED VOTING MODULE")

    print("=" * 60)

    print()

    print("Functions Available")

    print("------------------------------")

    print("✓ weighted_vote()")

    print("✓ vote_statistics()")

    print("✓ print_votes()")

    print()

    print("Module Ready.")