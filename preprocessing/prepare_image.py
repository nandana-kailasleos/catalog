from pathlib import Path

import cv2
import numpy as np
from astropy.io import fits


def prepare_image(image_path):
    """
    Prepare either

        • PNG/JPG synthetic image

    or

        • SkyView FITS image

    Returns
    -------
    uint8 grayscale image
    """

    image_path = Path(image_path)

    suffix = image_path.suffix.lower()

    # ==========================================================
    # FITS IMAGE
    # ==========================================================

    if suffix == ".fits":

        image = fits.getdata(image_path).astype(np.float32)

        # ------------------------------------------------------
        # Remove invalid values
        # ------------------------------------------------------

        image = np.nan_to_num(
            image,
            nan=0.0,
            posinf=0.0,
            neginf=0.0
        )

        # ------------------------------------------------------
        # Robust contrast stretch
        # ------------------------------------------------------

        low = np.percentile(image, 1)

        high = np.percentile(image, 99)

        image = np.clip(image, low, high)

        image = (image - low) / (high - low + 1e-8)

        image *= 255.0

        image = np.clip(image, 0, 255)

        image = image.astype(np.uint8)

        # ------------------------------------------------------
        # Remove smooth sky background
        # ------------------------------------------------------

        background = cv2.medianBlur(image, 51)

        image = cv2.subtract(image, background)

        # ------------------------------------------------------
        # Mild denoising
        # ------------------------------------------------------

        image = cv2.GaussianBlur(
            image,
            (3, 3),
            0
        )

        # ------------------------------------------------------
        # Save debug image
        # ------------------------------------------------------

        Path("results").mkdir(
            parents=True,
            exist_ok=True
        )

        cv2.imwrite(
            "results/prepared_image.png",
            image
        )

        print(
            "Prepared image saved : results/prepared_image.png"
        )

        return image

    # ==========================================================
    # PNG / JPG IMAGE
    # ==========================================================

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_GRAYSCALE
    )

    if image is None:

        raise RuntimeError(
            f"Cannot load image : {image_path}"
        )

    Path("results").mkdir(
        parents=True,
        exist_ok=True
    )

    cv2.imwrite(
        "results/prepared_image.png",
        image
    )

    print(
        "Prepared image saved : results/prepared_image.png"
    )

    return image