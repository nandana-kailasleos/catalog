"""
confidence.py

Final confidence estimation.

Pipeline

Weighted Voting
        │
RANSAC Verification
        │
Confidence Score
"""

import numpy as np


# ----------------------------------------------------------
# Geometry Confidence
# ----------------------------------------------------------

def geometry_confidence(candidate):

    if "combined_score" in candidate:
        return float(candidate["combined_score"])

    residual = candidate.get("residual", 1.0)

    return float(np.exp(-residual / 0.02))


# ----------------------------------------------------------
# Brightness Confidence
# ----------------------------------------------------------

def photometric_confidence(candidate):

    return float(

        candidate.get(

            "brightness_similarity",

            candidate.get(

                "brightness_score",

                1.0

            )

        )

    )


# ----------------------------------------------------------
# RANSAC Confidence
# ----------------------------------------------------------

def ransac_confidence(candidate):

    if "mean_residual" not in candidate:

        return 1.0

    return float(

        np.exp(

            -candidate["mean_residual"] / 0.02

        )

    )


# ----------------------------------------------------------
# Match Confidence
# ----------------------------------------------------------

def match_confidence(candidate):

    n = len(candidate["catalog_ids"])

    if n >= 6:
        return 1.0

    if n == 5:
        return 0.95

    if n == 4:
        return 0.90

    if n == 3:
        return 0.80

    return 0.50


# ----------------------------------------------------------
# Voting Confidence
# ----------------------------------------------------------

def voting_confidence(candidate):

    return float(

        candidate.get(

            "normalized_vote",

            1.0

        )

    )


# ----------------------------------------------------------
# Final Confidence
# ----------------------------------------------------------

def confidence_score(candidate):

    geometry = geometry_confidence(candidate)

    photometric = photometric_confidence(candidate)

    ransac = ransac_confidence(candidate)

    matched = match_confidence(candidate)

    voting = voting_confidence(candidate)

    confidence = (

        0.25 * geometry +

        0.20 * photometric +

        0.20 * ransac +

        0.15 * matched +

        0.20 * voting

    )

    confidence = float(

        np.clip(confidence * 100.0, 0.0, 100.0)

    )

    candidate["geometry_score"] = geometry
    candidate["photometric_score"] = photometric
    candidate["ransac_score"] = ransac
    candidate["match_score"] = matched
    candidate["vote_score"] = voting
    candidate["confidence"] = confidence

    return confidence


# ----------------------------------------------------------
# Diagnostic
# ----------------------------------------------------------

def print_confidence(candidate):

    print()

    print("=" * 60)

    print("FINAL CONFIDENCE")

    print("=" * 60)

    print(f"Geometry Score     : {candidate['geometry_score']:.3f}")
    print(f"Photometric Score  : {candidate['photometric_score']:.3f}")
    print(f"RANSAC Score       : {candidate['ransac_score']:.3f}")
    print(f"Matched Stars      : {candidate['match_score']:.3f}")
    print(f"Voting Score       : {candidate['vote_score']:.3f}")

    print("-" * 60)

    print(f"FINAL CONFIDENCE   : {candidate['confidence']:.2f}%")

    print("=" * 60)


# ----------------------------------------------------------
# Self Test
# ----------------------------------------------------------

if __name__ == "__main__":

    test = {

        "residual": 0.011,

        "brightness_similarity": 0.96,

        "mean_residual": 0.012,

        "catalog_ids": [1, 2, 3, 4],

        "normalized_vote": 0.93,

        "combined_score": 0.94

    }

    score = confidence_score(test)

    print_confidence(test)