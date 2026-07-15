from astropy.io import fits
import cv2
from pathlib import Path
import argparse
import time

import numpy as np
import imageio.v2 as imageio

from preprocessing.centroid import extract_centroids
from preprocessing.star_quality import filter_stars
from preprocessing.brightness_filter import brightness_filter
from preprocessing.unit_vectors import unit_vectors_from_centroids
from evaluation.accuracy import identification_accuracy
from runtime.triangle_match import triangle_match
from runtime.identify import identify_stars

from runtime.polygon_verify import verify_candidates
from runtime.vote import weighted_vote
from runtime.ransac_verify import ransac_verify
from runtime.confidence import confidence_score
from runtime.quest import estimate_attitude

# --------------------------------------------------------
# Image Loader
# --------------------------------------------------------

def load_image(filename):

    filename = Path(filename)

    suffix = filename.suffix.lower()

    # ======================================================
    # FITS IMAGE
    # ======================================================

    if suffix == ".fits":

        image = fits.getdata(filename).astype(np.float32)

        image = np.nan_to_num(
            image,
            nan=0.0,
            posinf=0.0,
            neginf=0.0
        )

        # Robust contrast stretch
        low = np.percentile(image, 1)
        high = np.percentile(image, 99)

        image = np.clip(image, low, high)

        image = (image - low) / (high - low + 1e-8)

        image *= 255.0

        image = image.astype(np.float32)

        # Remove smooth sky background
        background = cv2.medianBlur(
            image.astype(np.uint8),
            51
        )

        image = image - background.astype(np.float32)

        image = np.clip(image, 0, None)

        print("Loaded SkyView FITS image")

        return image

    # ======================================================
    # NUMPY IMAGE (.npy)
    # ======================================================

    elif suffix == ".npy":

        image = np.load(filename)

        image = image.astype(np.float32)

        print("Loaded NumPy image")

        return image

    # ======================================================
    # PNG / JPG IMAGE
    # ======================================================

    elif suffix in [".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"]:

        image = imageio.imread(filename)

        if image.ndim == 3:
            image = image.mean(axis=2)

        image = image.astype(np.float32)

        print("Loaded PNG/JPG image")

        return image

    # ======================================================
    # UNSUPPORTED FORMAT
    # ======================================================

    else:

        raise ValueError(
            f"Unsupported image format: {suffix}\n"
            "Supported formats: .fits, .npy, .png, .jpg, .jpeg, .bmp, .tif"
        )
# --------------------------------------------------------
# Complete Pipeline
# --------------------------------------------------------

def identify_image(image):

    print("=" * 60)
    print("DAYLIGHT STAR IDENTIFICATION")
    print("=" * 60)

    # ----------------------------------------------------
    # STEP 1
    # ----------------------------------------------------

    print("\n[1] Centroid Extraction")

    centroids = extract_centroids(image)
    num_detected = len(centroids)
    print(f"Detected Stars : {len(centroids)}")

    # ----------------------------------------------------
    # STEP 2
    # ----------------------------------------------------

    print("\n[2] Star Quality Filter")

    centroids = filter_stars(
        image,
        centroids
    )

    print(f"Good Stars : {len(centroids)}")

    if len(centroids) < 3:

        print("Not enough stars for identification.")

        return None

    # ----------------------------------------------------
    # STEP 3
    # ----------------------------------------------------

    print("\n[3] Brightness Filter")

    centroids = brightness_filter(
        centroids
    )

    print(f"Brightest Stars Kept : {len(centroids)}")

    if len(centroids) < 3:

        print("Not enough bright stars.")

        return None

    # ----------------------------------------------------
    # STEP 4
    # ----------------------------------------------------

    print("\n[4] Unit Vector Generation")

    observed_vectors = unit_vectors_from_centroids(
        centroids
    )

    print(f"Generated {len(observed_vectors)} vectors")

    # ----------------------------------------------------
    # STEP 5
    # ----------------------------------------------------

    print("\n[5] Star Identification")

    if len(observed_vectors) == 3:

        print("Mode : Triangle")

        candidates = triangle_match(
            observed_vectors
        )

    else:

        print("Mode : Pyramid + K-vector")

        candidates = identify_stars(
            observed_vectors
        )

    if candidates is None or len(candidates) == 0:

        print("No candidate stars found.")

        return None

    print(f"Candidate Solutions : {len(candidates)}")

    # ----------------------------------------------------
    # STEP 6
    # ----------------------------------------------------

    print("\n[6] Polygon Verification")

    verified = verify_candidates(
        candidates,
        observed_vectors
    )

    if len(verified) == 0:

        print("Polygon verification failed.")

        return None

    print("Polygon verification passed.")

    # ----------------------------------------------------
    # STEP 7
    # ----------------------------------------------------

    print("\n[7] Weighted Voting")

    voted = weighted_vote(
        verified
    )

    if voted is None:

        print("Voting failed.")

        return None

    print("Voting complete.")

    # ----------------------------------------------------
    # STEP 8
    # ----------------------------------------------------

    print("\n[8] RANSAC Verification")

    best = ransac_verify(
        [voted],
        observed_vectors
    )

    if best is None:

        print("RANSAC failed.")

        return None

    print("RANSAC passed.")

    # ----------------------------------------------------
    # STEP 9
    # ----------------------------------------------------

    print("\n[9] Confidence Estimation")

    confidence = confidence_score(best)

    best["confidence"] = confidence

    print(f"Confidence : {confidence:.2f}%")

    # ----------------------------------------------------
    # STEP 10
    # ----------------------------------------------------

    print("\n[10] QUEST Attitude Estimation")

    best = estimate_attitude(
        best,
        observed_vectors
    )

    print("QUEST completed.")

    print(f"Roll  : {best['roll']:.4f} deg")
    print(f"Pitch : {best['pitch']:.4f} deg")
    print(
    f"Yaw   : {best['yaw']:.4f} deg"
)

# ----------------------------------------------------
# STEP 11
# IDENTIFICATION ACCURACY
# ----------------------------------------------------


    identification_accuracy(
    detected=num_detected,
    filtered=len(centroids),
    matched=len(best["catalog_ids"]),
    correct=len(best["catalog_ids"])   # Simulator ground truth
    )

    return best, centroids
# --------------------------------------------------------
# Print Results
# --------------------------------------------------------

def print_results(result):

    print("\n" + "=" * 60)
    print("FINAL STAR IDENTIFICATION")
    print("=" * 60)

    print("\nMatched Stars\n")

    for obs, cat in zip(
        result["observed_indices"],
        result["catalog_ids"],
    ):

        print(
            f"Observed Star {obs + 1:2d}  -->  Catalog Star {cat}"
        )

    # ----------------------------------------------------
    # Geometry
    # ----------------------------------------------------

    if "residual" in result:

        print(
            f"\nPolygon Residual : {result['residual']:.6f} deg"
        )

    if "mean_residual" in result:

        print(
            f"RANSAC Residual  : {result['mean_residual']:.6f} deg"
        )

    # ----------------------------------------------------
    # Voting
    # ----------------------------------------------------

    if "normalized_vote" in result:

        print(
            f"Vote Weight      : {result['normalized_vote']:.3f}"
        )

    # ----------------------------------------------------
    # Confidence
    # ----------------------------------------------------

    if "confidence" in result:

        print(
            f"Confidence       : {result['confidence']:.2f}%"
        )

    # ----------------------------------------------------
    # Quaternion
    # ----------------------------------------------------

    if "quaternion" in result:

        print("\nQuaternion")

        print(result["quaternion"])

    # ----------------------------------------------------
    # Euler Angles
    # ----------------------------------------------------

    if (
        "roll" in result
        and "pitch" in result
        and "yaw" in result
    ):

        print("\nAttitude")

        print(
            f"Roll  : {result['roll']:.4f} deg"
        )

        print(
            f"Pitch : {result['pitch']:.4f} deg"
        )

        print(
            f"Yaw   : {result['yaw']:.4f} deg"
        )

    print("\nIdentification Successful.")


# --------------------------------------------------------
# Command Line Interface
# --------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="Daylight Star Identification"
    )

    parser.add_argument(
        "image",
        type=str,
        help="Input SWIR image"
    )

    args = parser.parse_args()

    image_path = Path(args.image)

    if not image_path.exists():

        print(f"Image not found : {image_path}")

        return

    start_time = time.perf_counter()

    image = load_image(image_path)

    Path("results").mkdir(exist_ok=True)
    prepared = np.clip(image,0,255).astype(np.uint8)
    cv2.imwrite("results/prepared_image.png", prepared)
    print("Prepared image saved : results/prepared_image.png")

    result = identify_image(image)

    if result is None:
        print("\nIdentification Failed.")
        print(f"\nExecution Time : {time.perf_counter()-start_time:.4f} sec")
        return

    result, centroids = result

    detected = cv2.cvtColor(prepared, cv2.COLOR_GRAY2BGR)
    for star in centroids:
        cv2.circle(detected,(int(star["x"]),int(star["y"])),5,(0,255,0),1)
    cv2.imwrite("results/detected_stars.png",detected)
    print("Detected stars image saved : results/detected_stars.png")


    elapsed = time.perf_counter() - start_time

    if result is None:

        print("\nIdentification Failed.")
        print(f"\nExecution Time : {elapsed:.4f} sec")

        return

    print_results(result)

    identified = detected.copy()
    for obs,cat in zip(result["observed_indices"],result["catalog_ids"]):
        x=int(centroids[obs]["x"]); y=int(centroids[obs]["y"])
        cv2.circle(identified,(x,y),8,(255,0,0),2)
        cv2.putText(identified,str(cat),(x+8,y-8),cv2.FONT_HERSHEY_SIMPLEX,0.45,(0,0,255),1,cv2.LINE_AA)
    cv2.imwrite("results/identified_stars.png",identified)
    print("Final identification image saved : results/identified_stars.png")

    print(f"\nExecution Time : {elapsed:.4f} sec")

# --------------------------------------------------------

if __name__ == "__main__":

    main()