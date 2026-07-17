"""
runtime/final_identification.py

Scene Identification Pipeline

Input
-----
Scene
[
    {
        pixel,
        line,
        magnitude
    }
]

Output
------
Detected Star IDs
Confidence
Rotation Matrix
Quaternion
Roll
Pitch
Yaw
"""

import numpy as np

from preprocessing.pixel_to_vector import pixel_to_vector

from runtime.identify import identify_stars
from runtime.polygon_verify import verify_candidates
from runtime.vote import weighted_vote
from runtime.ransac_verify import ransac_verify
from runtime.confidence import confidence_score
from runtime.quest import estimate_attitude


# ---------------------------------------------------------
# Scene -> Unit Vectors
# ---------------------------------------------------------

def scene_to_vectors(scene):

    vectors = []

    for star in scene:

        vectors.append(

            pixel_to_vector(

                star["pixel"],

                star["line"]

            )

        )

    return np.asarray(vectors)


# ---------------------------------------------------------
# Identify Scene
# ---------------------------------------------------------

def identify_scene(scene):

    observed_vectors = scene_to_vectors(scene)

    if len(observed_vectors) < 3:

        raise ValueError(
            "Need at least 3 stars."
        )

    # -----------------------------------------------
    # Pyramid
    # -----------------------------------------------

    candidates = identify_stars(
        observed_vectors
    )

    if len(candidates) == 0:

        return {

            "success": False,

            "message": "No candidate found."

        }

    # -----------------------------------------------
    # Polygon Verification
    # -----------------------------------------------

    verified = verify_candidates(

        candidates,

        observed_vectors,

        centroids=scene

    )

    if len(verified) == 0:

        return {

            "success": False,

            "message": "Polygon verification failed."

        }

    # -----------------------------------------------
    # Weighted Voting
    # -----------------------------------------------

    best = weighted_vote(
        verified
    )

    if best is None:

        return {

            "success": False,

            "message": "Voting failed."

        }

    # -----------------------------------------------
    # RANSAC
    # -----------------------------------------------

    best = ransac_verify(

        verified,

        observed_vectors

    )

    if best is None:

        return {

            "success": False,

            "message": "RANSAC failed."

        }

    # -----------------------------------------------
    # Confidence
    # -----------------------------------------------

    confidence = confidence_score(
        best
    )

    # -----------------------------------------------
    # QUEST
    # -----------------------------------------------

    best = estimate_attitude(

        best,

        observed_vectors

    )

    # -----------------------------------------------
    # Final Result
    # -----------------------------------------------

    result = {

        "success": True,

        "catalog_ids":

            list(best["catalog_ids"]),

        "mapping":

            best["mapping"],

        "confidence":

            confidence,

        "rotation_matrix":

            best["rotation_matrix"],

        "quaternion":

            best["quaternion"],

        "roll":

            best["roll"],

        "pitch":

            best["pitch"],

        "yaw":

            best["yaw"]

    }

    return result


# ---------------------------------------------------------
# Print Result
# ---------------------------------------------------------

def print_result(result):

    print()

    print("=" * 60)

    print("FINAL IDENTIFICATION")

    print("=" * 60)

    if not result["success"]:

        print(result["message"])

        return

    print()

    print("Detected Star IDs")

    print(result["catalog_ids"])

    print()

    print(

        f"Confidence : "

        f"{result['confidence']:.2f}%"

    )

    print()

    print("Rotation Matrix")

    print(result["rotation_matrix"])

    print()

    print("Quaternion")

    print(result["quaternion"])

    print()

    print(

        f"Roll  : {result['roll']:.2f}"

    )

    print(

        f"Pitch : {result['pitch']:.2f}"

    )

    print(

        f"Yaw   : {result['yaw']:.2f}"

    )

    print()

    print("=" * 60)


# ---------------------------------------------------------
# Test
# ---------------------------------------------------------

if __name__ == "__main__":

    scene = [

        {

            "pixel": 512,

            "line": 400,

            "magnitude": 2.1,

            "flux": 300

        },

        {

            "pixel": 410,

            "line": 250,

            "magnitude": 3.0,

            "flux": 200

        },

        {

            "pixel": 700,

            "line": 500,

            "magnitude": 2.8,

            "flux": 220

        },

        {

            "pixel": 300,

            "line": 350,

            "magnitude": 4.0,

            "flux": 150

        }

    ]

    result = identify_scene(scene)

    print_result(result)