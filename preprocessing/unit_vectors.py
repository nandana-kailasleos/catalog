
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    IMAGE_WIDTH_PX, IMAGE_HEIGHT_PX,
    PRINCIPAL_POINT_X, PRINCIPAL_POINT_Y,
    FOCAL_LENGTH_PX,
)


def pixels_to_unit_vectors(centroids_x, centroids_y,
                            focal_length_px=None,
                            cx=None, cy=None):
    
    focal_length_px = FOCAL_LENGTH_PX if focal_length_px is None else focal_length_px
    cx = PRINCIPAL_POINT_X if cx is None else cx
    cy = PRINCIPAL_POINT_Y if cy is None else cy

    x = np.atleast_1d(np.asarray(centroids_x, dtype=np.float64))
    y = np.atleast_1d(np.asarray(centroids_y, dtype=np.float64))

    # Camera-frame ray direction, boresight along +Z
    vx = (x - cx) / focal_length_px
    vy = (y - cy) / focal_length_px
    vz = np.ones_like(x)

    vectors = np.column_stack((vx, vy, vz))
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    vectors = vectors / norms

    return vectors


def unit_vectors_from_centroids(centroids, **kwargs):
    
    return pixels_to_unit_vectors(centroids["x"], centroids["y"], **kwargs)


def angular_separation(v1, v2):
   
    dot = np.clip(np.dot(v1, v2), -1.0, 1.0)
    return np.arccos(dot)


if __name__ == "__main__":
    print("Self-test: unit vector generation + FOV sanity check\n")

    print(f"Image size      : {IMAGE_WIDTH_PX} x {IMAGE_HEIGHT_PX} px")
    print(f"Focal length    : {FOCAL_LENGTH_PX:.3f} px")
    print(f"Principal point : ({PRINCIPAL_POINT_X}, {PRINCIPAL_POINT_Y})\n")

    # Corner/edge check: by construction, a star at the image's left
    # or right edge (same row as the principal point) should sit at
    # exactly FOV_DEG/2 from boresight — confirms the pinhole model
    # matches the configured FOV.
    from config import FOV_DEG

    test_points_x = [PRINCIPAL_POINT_X, 0, IMAGE_WIDTH_PX, PRINCIPAL_POINT_X]
    test_points_y = [PRINCIPAL_POINT_Y, PRINCIPAL_POINT_Y, PRINCIPAL_POINT_Y, 0]
    labels = ["center", "left edge", "right edge", "top edge"]

    vectors = pixels_to_unit_vectors(test_points_x, test_points_y)
    boresight = np.array([0.0, 0.0, 1.0])

    print(f"Configured FOV  : {FOV_DEG} deg (expect edges at {FOV_DEG/2:.3f} deg)\n")
    for label, v in zip(labels, vectors):
        ang = np.degrees(angular_separation(v, boresight))
        print(f"  {label:12s}: angle from boresight = {ang:.4f} deg")

    # Also confirm angles BETWEEN two centroids are preserved sensibly:
    # two stars each FOV_DEG/2 from boresight, on opposite edges,
    # should be ~FOV_DEG apart from each other.
    left_right_angle = np.degrees(angular_separation(vectors[1], vectors[2]))
    print(f"\n  left-to-right edge angle = {left_right_angle:.4f} deg "
          f"(expect ~{FOV_DEG:.3f} deg)")
