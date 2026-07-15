"""
detect_stars.py

Detect stars from an astronomical image.

Pipeline

Image
    │
Gaussian Blur
    │
Adaptive Threshold
    │
Blob Detection
    │
Centroid Extraction
    │
Brightness Measurement
    │
Save Centroids
"""

from pathlib import Path

import cv2
import numpy as np


# ---------------------------------------------------------
# Load Image
# ---------------------------------------------------------

def load_image(image_path):

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(image_path)

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:
        raise RuntimeError("Unable to load image.")

    return image


# ---------------------------------------------------------
# Image Preprocessing
# ---------------------------------------------------------

def preprocess_image(image):

    blurred = cv2.GaussianBlur(
        image,
        (5, 5),
        0
    )

    return blurred


# ---------------------------------------------------------
# Blob Detector
# ---------------------------------------------------------

def create_detector():

    params = cv2.SimpleBlobDetector_Params()

    params.filterByArea = True
    params.minArea = 10
    params.maxArea = 300

    params.filterByCircularity = True
    params.minCircularity = 0.60

    params.filterByConvexity = False

    params.filterByInertia = False

    params.filterByColor = True
    params.blobColor = 255

    params.minThreshold = 120
    params.maxThreshold = 255

    detector = cv2.SimpleBlobDetector_create(params)

    return detector


# ---------------------------------------------------------
# Detect Stars
# ---------------------------------------------------------

def detect_stars(image):

    detector = create_detector()

    keypoints = detector.detect(image)

    stars = []

    for kp in keypoints:

        x = kp.pt[0]
        y = kp.pt[1]

        r = kp.size / 2.0

        radius = max(2, int(r))

        x0 = max(0, int(x - radius))
        x1 = min(image.shape[1], int(x + radius))

        y0 = max(0, int(y - radius))
        y1 = min(image.shape[0], int(y + radius))

        patch = image[y0:y1, x0:x1]

        flux = float(np.sum(patch))

        stars.append({

            "x": float(x),

            "y": float(y),

            "flux": flux,

            "radius": radius

        })

    stars.sort(
        key=lambda s: s["flux"],
        reverse=True
    )

    return stars
# ---------------------------------------------------------
# Print Detected Stars
# ---------------------------------------------------------

def print_stars(stars, limit=20):

    print("=" * 60)
    print("DETECTED STARS")
    print("=" * 60)

    print(f"Detected : {len(stars)}")
    print()

    print(
        f"{'ID':<5}"
        f"{'X':>10}"
        f"{'Y':>10}"
        f"{'Flux':>12}"
        f"{'Radius':>10}"
    )

    print("-" * 52)

    for i, star in enumerate(stars[:limit]):

        print(
            f"{i:<5}"
            f"{star['x']:>10.1f}"
            f"{star['y']:>10.1f}"
            f"{star['flux']:>12.1f}"
            f"{star['radius']:>10}"
        )

    if len(stars) > limit:

        print()
        print(f"... {len(stars)-limit} more stars")


# ---------------------------------------------------------
# Save Centroids
# ---------------------------------------------------------

def save_centroids(
    stars,
    filename="database/centroids.npy"
):

    arr = np.array([

        [
            s["x"],
            s["y"],
            s["flux"]
        ]

        for s in stars

    ])

    Path(filename).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    np.save(filename, arr)

    print()
    print("Centroids saved :", filename)


# ---------------------------------------------------------
# Statistics
# ---------------------------------------------------------

def show_statistics(stars):

    if len(stars) == 0:

        print("\nNo stars detected.")

        return

    flux = np.array([

        s["flux"]

        for s in stars

    ])

    print()

    print("=" * 60)
    print("STAR STATISTICS")
    print("=" * 60)

    print("Detected Stars :", len(stars))

    print(
        "Average Flux   :",
        round(float(np.mean(flux)), 2)
    )

    print(
        "Maximum Flux   :",
        round(float(np.max(flux)), 2)
    )

    print(
        "Minimum Flux   :",
        round(float(np.min(flux)), 2)
    )
# ---------------------------------------------------------
# Draw Detected Stars
# ---------------------------------------------------------

def draw_detections(
    image,
    stars,
    identified=None,
    output_file="results/identified_stars.png"
):

    output = cv2.cvtColor(
        image,
        cv2.COLOR_GRAY2BGR
    )

    # Draw all detected stars
    for star in stars:

        x = int(star["x"])
        y = int(star["y"])

        cv2.circle(
            output,
            (x, y),
            5,
            (0, 255, 0),
            1
        )

    # Draw identified stars
    if identified is not None:

        for item in identified:

            obs = item["observed"]

            if obs >= len(stars):
                continue

            x = int(stars[obs]["x"])
            y = int(stars[obs]["y"])

            label = str(item["designation"])

            # Blue circle
            cv2.circle(
                output,
                (x, y),
                8,
                (255, 0, 0),
                2
            )

            # Red label
            cv2.putText(
                output,
                label,
                (x + 8, y - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.40,
                (0, 0, 255),
                1,
                cv2.LINE_AA
            )

    Path(output_file).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cv2.imwrite(
        output_file,
        output
    )

    print()
    print("Annotated image saved :", output_file)


# ---------------------------------------------------------
# Save Overlay Only
# ---------------------------------------------------------

def save_overlay(
    image,
    stars,
    filename="results/detected_stars.png"
):

    draw_detections(
        image=image,
        stars=stars,
        identified=None,
        output_file=filename
    )
# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main():

    IMAGE = "images/simulated_daylight_8bit.png"

    print("=" * 60)
    print("STAR DETECTION")
    print("=" * 60)

    # Load image
    image = load_image(IMAGE)

    print("Image Size :", image.shape)
    print()

    # Preprocess
    processed = preprocess_image(image)

    # Detect stars
    stars = detect_stars(processed)

    # Print detections
    print_stars(stars)

    # Statistics
    show_statistics(stars)

    # Save centroids
    save_centroids(stars)

    # Save overlay image
    save_overlay(image, stars)

    print()
    print("=" * 60)
    print("FINAL RESULT")
    print("=" * 60)

    print("Total Stars Detected :", len(stars))
    print("Centroids File       : database/centroids.npy")
    print("Overlay Image        : results/detected_stars.png")
    print("Status               : SUCCESS")

    print("=" * 60)


# ---------------------------------------------------------
# Script Entry
# ---------------------------------------------------------

if __name__ == "__main__":
    main()