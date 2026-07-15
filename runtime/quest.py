"""
quest.py

Attitude estimation from matched stars.

Inputs
------
Observed unit vectors
Catalog unit vectors

Outputs
-------
Rotation Matrix
Quaternion
Roll
Pitch
Yaw
"""

from pathlib import Path

import numpy as np


# ----------------------------------------------------------
# Load catalog vectors
# ----------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

CATALOG_VECTORS = np.load(
    ROOT / "database" / "stars_vectors.npy"
)


# ----------------------------------------------------------
# Rotation Matrix
# ----------------------------------------------------------

def estimate_rotation(observed_vectors,
                      catalog_ids,
                      observed_indices):
    """
    Estimate optimal rotation matrix.
    """

    B = observed_vectors[
        list(observed_indices)
    ]

    R = CATALOG_VECTORS[
        list(catalog_ids)
    ]

    H = B.T @ R

    U, S, Vt = np.linalg.svd(H)

    rotation = Vt.T @ U.T

    if np.linalg.det(rotation) < 0:

        Vt[-1] *= -1

        rotation = Vt.T @ U.T

    return rotation


# ----------------------------------------------------------
# Rotation Matrix -> Quaternion
# ----------------------------------------------------------

def rotation_to_quaternion(R):

    q = np.empty(4)

    trace = np.trace(R)

    if trace > 0:

        s = np.sqrt(trace + 1.0) * 2

        q[0] = 0.25 * s

        q[1] = (R[2,1] - R[1,2]) / s

        q[2] = (R[0,2] - R[2,0]) / s

        q[3] = (R[1,0] - R[0,1]) / s

    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:

        s = np.sqrt(1 + R[0,0] - R[1,1] - R[2,2]) * 2

        q[0] = (R[2,1] - R[1,2]) / s

        q[1] = 0.25 * s

        q[2] = (R[0,1] + R[1,0]) / s

        q[3] = (R[0,2] + R[2,0]) / s

    elif R[1,1] > R[2,2]:

        s = np.sqrt(1 + R[1,1] - R[0,0] - R[2,2]) * 2

        q[0] = (R[0,2] - R[2,0]) / s

        q[1] = (R[0,1] + R[1,0]) / s

        q[2] = 0.25 * s

        q[3] = (R[1,2] + R[2,1]) / s

    else:

        s = np.sqrt(1 + R[2,2] - R[0,0] - R[1,1]) * 2

        q[0] = (R[1,0] - R[0,1]) / s

        q[1] = (R[0,2] + R[2,0]) / s

        q[2] = (R[1,2] + R[2,1]) / s

        q[3] = 0.25 * s

    q /= np.linalg.norm(q)

    return q


# ----------------------------------------------------------
# Euler Angles
# ----------------------------------------------------------

def rotation_to_euler(R):

    roll = np.degrees(

        np.arctan2(
            R[2,1],
            R[2,2]
        )

    )

    pitch = np.degrees(

        np.arcsin(
            -R[2,0]
        )

    )

    yaw = np.degrees(

        np.arctan2(
            R[1,0],
            R[0,0]
        )

    )

    return roll, pitch, yaw


# ----------------------------------------------------------
# QUEST
# ----------------------------------------------------------

def estimate_attitude(candidate,
                      observed_vectors):

    rotation = estimate_rotation(

        observed_vectors,

        candidate["catalog_ids"],

        candidate["observed_indices"]

    )

    quaternion = rotation_to_quaternion(
        rotation
    )

    roll, pitch, yaw = rotation_to_euler(
        rotation
    )

    candidate["rotation_matrix"] = rotation

    candidate["quaternion"] = quaternion

    candidate["roll"] = float(roll)

    candidate["pitch"] = float(pitch)

    candidate["yaw"] = float(yaw)

    return candidate


# ----------------------------------------------------------
# Self Test
# ----------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("QUEST MODULE LOADED")
    print("=" * 60)
    print("Ready for attitude estimation.")