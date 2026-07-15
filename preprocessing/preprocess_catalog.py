import pandas as pd
import numpy as np
from pathlib import Path


# --------------------------------------------------------
# Paths
# --------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "catalog" / "2mass.csv"
OUTPUT_FILE = ROOT / "catalog" / "filtered_catalog.csv"


# --------------------------------------------------------
# Load catalog
# --------------------------------------------------------

print("Loading 2MASS catalog...")

catalog = pd.read_csv(INPUT_FILE)

print(f"Original stars : {len(catalog)}")


# --------------------------------------------------------
# Keep required columns
# --------------------------------------------------------

catalog = catalog[
    [
        "designation",
        "ra",
        "dec",
        "k_m"
    ]
]


# --------------------------------------------------------
# Remove missing values
# --------------------------------------------------------

catalog = catalog.dropna()


# --------------------------------------------------------
# SWIR magnitude filter
# --------------------------------------------------------

catalog = catalog[
    (catalog["k_m"] >= -4.0) &
    (catalog["k_m"] <= 4.0)
]

print(f"After magnitude filter : {len(catalog)}")


# --------------------------------------------------------
# Assign numeric Star IDs
# --------------------------------------------------------

catalog = catalog.reset_index(drop=True)

catalog.insert(
    0,
    "star_id",
    range(len(catalog))
)


# --------------------------------------------------------
# Convert RA/DEC to Unit Vector
# --------------------------------------------------------

ra = np.radians(catalog["ra"].values)
dec = np.radians(catalog["dec"].values)

catalog["ux"] = np.cos(dec) * np.cos(ra)
catalog["uy"] = np.cos(dec) * np.sin(ra)
catalog["uz"] = np.sin(dec)


# --------------------------------------------------------
# Save
# --------------------------------------------------------

catalog.to_csv(OUTPUT_FILE, index=False)

print()

print("Filtered catalog saved.")

print(f"Location : {OUTPUT_FILE}")

print()

print(catalog.head())