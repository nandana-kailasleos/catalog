"""
brightness_extractor.py

Extract brightness information from detected stars.

For every detected star compute

- Centroid
- Peak Brightness
- Integrated Brightness
- Area

These values are later used for
brightness-based star identification.
"""

import numpy as np
from scipy import ndimage


def extract_star_features(image, threshold=500):
    """
    Extract brightness properties of every detected star.

    Parameters
    ----------
    image : ndarray
        Detector image (uint16)

    threshold : int

    Returns
    -------
    list
    """

    binary = image > threshold

    labels, nstars = ndimage.label(binary)

    objects = ndimage.find_objects(labels)

    stars = []

    for label_id, sl in enumerate(objects, start=1):

        if sl is None:
            continue

        region = image[sl]

        mask = labels[sl] == label_id

        pixels = region[mask]

        if pixels.size == 0:
            continue

        total = pixels.sum()

        peak = pixels.max()

        area = pixels.size

        cy, cx = ndimage.center_of_mass(region, mask)

        x = sl[1].start + cx
        y = sl[0].start + cy

        stars.append(
            {
                "id": label_id,
                "x": float(x),
                "y": float(y),
                "peak": float(peak),
                "brightness": float(total),
                "area": int(area),
            }
        )

    return stars


if __name__ == "__main__":

    from simulator.camera import Camera
    from simulator.projection import project_catalog
    from simulator.optics import render_optics
    from simulator.atmosphere import apply_atmosphere
    from simulator.detector import SWIRDetector

    print("=" * 60)
    print("BRIGHTNESS EXTRACTION")
    print("=" * 60)

    cam = Camera()

    visible = project_catalog(cam)

    optical = render_optics(
        visible,
        cam,
    )

    atmosphere = apply_atmosphere(optical)

    detector = SWIRDetector(
        quantum_efficiency=cam.quantum_efficiency,
        gain=cam.gain,
        full_well=cam.full_well,
        bit_depth=cam.bit_depth,
    )

    detector_image = detector.capture(atmosphere)

    stars = extract_star_features(detector_image)

    print()

    print(f"Detected Stars : {len(stars)}")

    print()

    print(
        "{:>4} {:>8} {:>8} {:>12} {:>12} {:>8}".format(
            "ID",
            "X",
            "Y",
            "Peak",
            "Brightness",
            "Area",
        )
    )

    print("-" * 60)

    for s in stars:

        print(
            "{:4d} {:8.2f} {:8.2f} {:12.0f} {:12.0f} {:8d}".format(
                s["id"],
                s["x"],
                s["y"],
                s["peak"],
                s["brightness"],
                s["area"],
            )
        )