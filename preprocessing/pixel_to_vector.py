"""
pixel_to_vector.py

Convert detected star centroids into camera unit vectors.

Pipeline

Centroids (pixels)
        │
Principal Point Correction
        │
Normalized Camera Coordinates
        │
Perspective Projection
        │
Unit Vector
        │
observed_vectors.npy
"""

from pathlib import Path

import numpy as np


# ---------------------------------------------------------
# Camera Parameters
# ---------------------------------------------------------

IMAGE_WIDTH = 1024
IMAGE_HEIGHT = 1024

# Camera Field of View (degrees)
FOV_DEG = 8.0

# Principal point (image center)
CX = IMAGE_WIDTH / 2.0
CY = IMAGE_HEIGHT / 2.0


# ---------------------------------------------------------
# Focal Length (pixels)
# ---------------------------------------------------------

def focal_length_pixels():

    fov = np.deg2rad(FOV_DEG)

    return (IMAGE_WIDTH / 2.0) / np.tan(fov / 2.0)


# ---------------------------------------------------------
# Pixel → Unit Vector
# ---------------------------------------------------------

def pixel_to_vector(x, y):

    f = focal_length_pixels()

    xn = (x - CX) / f
    yn = (y - CY) / f

    vec = np.array([

        xn,
        yn,
        1.0

    ], dtype=float)

    vec /= np.linalg.norm(vec)

    return vec
# ---------------------------------------------------------
# Load Detected Centroids
# ---------------------------------------------------------

def load_centroids(
    filename="database/centroids.npy"
):

    filename = Path(filename)

    if not filename.exists():

        raise FileNotFoundError(
            f"{filename} not found."
        )

    return np.load(filename)


# ---------------------------------------------------------
# Convert All Stars
# ---------------------------------------------------------

def convert_all_vectors(centroids):

    vectors = []

    for star in centroids:

        x = star[0]
        y = star[1]

        vectors.append(
            pixel_to_vector(x, y)
        )

    return np.array(vectors)


# ---------------------------------------------------------
# Save Vectors
# ---------------------------------------------------------

def save_vectors(
    vectors,
    filename="database/observed_vectors.npy"
):

    filename = Path(filename)

    filename.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    np.save(
        filename,
        vectors
    )

    print()
    print("Vectors saved :", filename)


# ---------------------------------------------------------
# Display Sample Vectors
# ---------------------------------------------------------

def print_vectors(
    vectors,
    limit=5
):

    print("=" * 60)
    print("PIXEL TO VECTOR")
    print("=" * 60)
    print()

    n = min(limit, len(vectors))

    for i in range(n):

        print(f"Star {i}")

        print(vectors[i])

        print()
# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    print("=" * 60)
    print("PIXEL TO VECTOR CONVERSION")
    print("=" * 60)

    # Load detected star centroids
    centroids = load_centroids()

    print(f"\nDetected Stars : {len(centroids)}")

    # Convert pixels to unit vectors
    vectors = convert_all_vectors(centroids)

    # Print first few vectors
    print_vectors(vectors)

    # Save vectors
    save_vectors(vectors)

    print()
    print("=" * 60)
    print("FINAL RESULT")
    print("=" * 60)

    print("Input File   : database/centroids.npy")
    print("Output File  : database/observed_vectors.npy")
    print("Total Vectors:", len(vectors))
    print("Status       : SUCCESS")

    print("=" * 60)


# ---------------------------------------------------------
# Script Entry
# ---------------------------------------------------------

if __name__ == "__main__":
    main()