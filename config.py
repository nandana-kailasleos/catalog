# ============================================================
# config.py
# Central configuration for the SWIR daylight star identification
# pipeline. Every other script should import paths/parameters
# from here instead of hardcoding them, so there's one source
# of truth for the whole project.
# ============================================================

from pathlib import Path
import numpy as np

# ------------------------------------------------------------------
# Project root
# ------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent

# ------------------------------------------------------------------
# Catalog paths
# ------------------------------------------------------------------
CATALOG_DIR = ROOT / "catalog"
RAW_CATALOG = CATALOG_DIR / "2mass.csv"
THIN_FILE = CATALOG_DIR / "filtered_catalog.csv"

DATABASE_DIR = ROOT / "database"
STAR_VECTORS = DATABASE_DIR / "stars_vectors.npy"

# ------------------------------------------------------------------
# SWIR magnitude band
# ------------------------------------------------------------------
SWIR_MAG_MIN = -4.0
SWIR_MAG_MAX = 4.0

# ------------------------------------------------------------------
# Sensor field of view
# ------------------------------------------------------------------
FOV_MIN_DEG = 2.0
FOV_MAX_DEG = 5.0
FOV_DEG = FOV_MAX_DEG

BORESIGHT_RA_DEG = 290.0
BORESIGHT_DEC_DEG = -45.0

# ------------------------------------------------------------------
# FOV-filtered star subset
# ------------------------------------------------------------------
CACHE_FOV = DATABASE_DIR / "cache_fov.npy"
CACHE_FOV_IDX = DATABASE_DIR / "cache_fov_idx.npy"

# ------------------------------------------------------------------
# K-vector database
# ------------------------------------------------------------------
KVECTOR_FILE = DATABASE_DIR / "kvector_pairs.npy"
INDEX_FILE = DATABASE_DIR / "kvector_angles.npy"
K_ARRAY_FILE = DATABASE_DIR / "kvector_k.npy"
M_FILE = DATABASE_DIR / "kvector_m.npy"
Q_FILE = DATABASE_DIR / "kvector_q.npy"

# ------------------------------------------------------------------
# Pyramid database
# ------------------------------------------------------------------
PYRAMID_DB_FILE = DATABASE_DIR / "pyramid_db.npz"

# ------------------------------------------------------------------
# Camera / Sensor
# ------------------------------------------------------------------
IMAGE_WIDTH_PX = 1024
IMAGE_HEIGHT_PX = 1024

PRINCIPAL_POINT_X = IMAGE_WIDTH_PX / 2.0
PRINCIPAL_POINT_Y = IMAGE_HEIGHT_PX / 2.0

FOCAL_LENGTH_PX = (IMAGE_WIDTH_PX / 2.0) / np.tan(
    np.radians(FOV_DEG / 2.0)
)

# ------------------------------------------------------------------
# Centroid extraction
# ------------------------------------------------------------------
CENTROID_SIGMA_THRESH = 2.5
CENTROID_MIN_PIXELS = 2
CENTROID_MAX_PIXELS = 250
CENTROID_WINDOW_PAD = 3

# ------------------------------------------------------------------
# Star quality filtering
# ------------------------------------------------------------------
STAR_QUALITY_WINDOW = 7
STAR_QUALITY_MIN_SNR = 5.0
STAR_QUALITY_MIN_ROUNDNESS = 0.45
STAR_QUALITY_MIN_PIXELS = 3
STAR_QUALITY_MAX_PIXELS = 150

# ------------------------------------------------------------------
# Polygon database
# ------------------------------------------------------------------
POLYGON_DB_FILE = DATABASE_DIR / "polygon_database.npz"

# ------------------------------------------------------------------
# Triangle database
# ------------------------------------------------------------------
TRIANGLE_DB_FILE = DATABASE_DIR / "triangle_db.npz"

# ------------------------------------------------------------------
# Runtime matching parameters
# ------------------------------------------------------------------
TRIANGLE_EDGE_TOL = 0.003
TRIANGLE_RATIO_TOL = 0.02

PYRAMID_EDGE_TOL = 0.003
PYRAMID_RATIO_TOL = 0.02

KVECTOR_TOL_DEG = 0.05

POLYGON_TOPK = 10
POLYGON_VERIFY_THRESHOLD = 0.02

# ------------------------------------------------------------------
# Confidence
# ------------------------------------------------------------------
CONFIDENCE_THRESHOLD = 0.90

# ------------------------------------------------------------------
# Atmosphere simulation
# ------------------------------------------------------------------
ATMOSPHERIC_TRANSMISSION = 0.92
BACKGROUND_DN = 120.0
GRADIENT_STRENGTH = 15.0
HAZE_STRENGTH = 0.015
TURBULENCE_SIGMA = 0.003
VIGNETTING = 0.15
NOISE_SIGMA = 5.0