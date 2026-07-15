"""
brightness_score.py

Physics-based photometric matching.

Uses relative brightness instead of rank ordering.

Returns a score between 0 and 1.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

CATALOG = pd.read_csv(
    ROOT / "catalog" / "filtered_catalog.csv"
)

# ------------------------------------------
# Detect magnitude column
# ------------------------------------------

MAG_COLUMN = None

for col in ["k_m", "Kmag", "Vmag", "mag"]:

    if col in CATALOG.columns:

        MAG_COLUMN = col

        break

if MAG_COLUMN is None:

    raise RuntimeError("Magnitude column not found.")


# ------------------------------------------
# Magnitude → Relative Flux
# ------------------------------------------

def magnitude_to_flux(magnitude):

    return 10.0 ** (-0.4 * magnitude)


# ------------------------------------------
# Photometric Score
# ------------------------------------------

def compute_brightness_score(candidate, centroids):

    observed_flux = np.array(

        [

            centroids[i]["flux"]

            for i in candidate["observed_indices"]

        ],

        dtype=np.float64,

    )

    catalog_mag = np.array(

        [

            CATALOG.iloc[idx][MAG_COLUMN]

            for idx in candidate["catalog_ids"]

        ],

        dtype=np.float64,

    )

    catalog_flux = magnitude_to_flux(catalog_mag)

    # -------------------------------------
    # Normalize both
    # -------------------------------------

    observed_flux /= observed_flux.max()

    catalog_flux /= catalog_flux.max()

    # -------------------------------------
    # RMS Difference
    # -------------------------------------

    rms = np.sqrt(

        np.mean(

            (observed_flux - catalog_flux) ** 2

        )

    )

    # -------------------------------------
    # Convert to score
    # -------------------------------------

    score = np.exp(

        -4.0 * rms

    )

    return float(score)