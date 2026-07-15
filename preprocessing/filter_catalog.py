# ============================================================
# filter_catalog.py — FOV filter
#
# Selects the subset of catalog stars that fall inside the
# sensor's instantaneous field of view for a given boresight
# direction. This is the missing step that build_kvector.py and
# build_pyramid.py both expect ("cache_fov" / "cache_fov_idx") —
# run this BEFORE either of those.
#
# The sensor's FOV operates in the 2-5 deg range (config.FOV_MIN_DEG /
# FOV_MAX_DEG). FOV is treated as a full angle; stars are kept if
# their angular separation from the boresight is <= FOV/2 (a cone,
# not the true square/rectangular footprint of a real sensor, but a
# safe conservative superset of it).
#
# Run (from project root):
#   python -m preprocessing.filter_catalog
#   python -m preprocessing.filter_catalog --ra 290 --dec -45 --fov 5
# ============================================================

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    THIN_FILE,
    CACHE_FOV, CACHE_FOV_IDX,
    FOV_DEG, FOV_MIN_DEG, FOV_MAX_DEG,
    BORESIGHT_RA_DEG, BORESIGHT_DEC_DEG,
)


def radec_to_unit_vector(ra_deg, dec_deg):
    """Convert RA/Dec (degrees) to a unit vector [x, y, z]."""
    ra = np.radians(ra_deg)
    dec = np.radians(dec_deg)
    return np.array([
        np.cos(dec) * np.cos(ra),
        np.cos(dec) * np.sin(ra),
        np.sin(dec),
    ])


def filter_fov(boresight_ra_deg, boresight_dec_deg, fov_deg):
    """
    Return (vectors, indices) for every catalog star whose angular
    separation from the boresight direction is within fov_deg / 2
    (i.e. inside the cone defined by the sensor's full FOV angle).

    indices are row positions into THIN_FILE (and therefore also
    into stars_vectors.npy, since preprocess_catalog.py builds both
    from the same row order).
    """
    if not (FOV_MIN_DEG <= fov_deg <= FOV_MAX_DEG):
        print(f"WARNING: fov_deg={fov_deg} is outside the sensor's "
              f"operating range [{FOV_MIN_DEG}, {FOV_MAX_DEG}] deg.")

    df = pd.read_csv(THIN_FILE)
    vectors = df[["ux", "uy", "uz"]].values

    boresight = radec_to_unit_vector(boresight_ra_deg, boresight_dec_deg)

    half_angle = np.radians(fov_deg / 2.0)
    cos_thresh = np.cos(half_angle)

    dots = vectors @ boresight
    mask = dots >= cos_thresh

    indices = np.where(mask)[0]
    fov_vectors = vectors[indices]

    return fov_vectors, indices


def main():
    parser = argparse.ArgumentParser(description="FOV filter for the star catalog")
    parser.add_argument("--ra", type=float, default=BORESIGHT_RA_DEG,
                         help="Boresight RA in degrees (default: config.BORESIGHT_RA_DEG)")
    parser.add_argument("--dec", type=float, default=BORESIGHT_DEC_DEG,
                         help="Boresight Dec in degrees (default: config.BORESIGHT_DEC_DEG)")
    parser.add_argument("--fov", type=float, default=FOV_DEG,
                         help="Full field of view in degrees, 2-5 for this sensor "
                              "(default: config.FOV_DEG)")
    args = parser.parse_args()

    print("=" * 50)
    print("STEP: FOV FILTER")
    print("=" * 50)
    print(f"Boresight RA/Dec : {args.ra:.4f}, {args.dec:.4f} deg")
    print(f"FOV (full angle) : {args.fov:.2f} deg")

    vectors, indices = filter_fov(args.ra, args.dec, args.fov)

    print(f"Stars in FOV     : {len(indices)}")

    if len(indices) < 4:
        print("WARNING: fewer than 4 stars in this FOV — pyramid/polygon "
              "matching needs at least 4 stars per frame. Consider a "
              "different boresight or widen the FOV within [2, 5] deg.")

    CACHE_FOV.parent.mkdir(parents=True, exist_ok=True)
    np.save(CACHE_FOV, vectors)
    np.save(CACHE_FOV_IDX, indices)

    print(f"Saved: {CACHE_FOV}")
    print(f"Saved: {CACHE_FOV_IDX}")
    print("FOV filter complete.\n")

    return vectors, indices


if __name__ == "__main__":
    main()
