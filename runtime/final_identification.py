"""
runtime/final_identification.py

Final 2MASS Star Identification
"""

import cv2
import numpy as np
import pandas as pd

from config import CACHE_FOV

from preprocessing.detect_stars import (
    load_image,
    preprocess_image,
    detect_stars,
    draw_detections
)

from preprocessing.pixel_to_vector import pixel_to_vectors

from runtime.identify import identify_stars
from runtime.polygon_verify import verify_candidates
from runtime.vote import weighted_vote
from runtime.ransac_verify import ransac_verify
from runtime.confidence import confidence_score


# -------------------------------------------------------
# Load 2MASS Catalog
# -------------------------------------------------------

catalog = pd.read_csv(
    "catalog/filtered_catalog.csv"
)