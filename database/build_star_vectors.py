import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CATALOG = ROOT / "catalog" / "filtered_catalog.csv"
OUTPUT = ROOT / "database" / "stars_vectors.npy"

print("=" * 50)
print("BUILDING STAR UNIT VECTORS")
print("=" * 50)

df = pd.read_csv(CATALOG)

print(f"Loaded {len(df)} stars")

ra = np.radians(df["ra"].values)
dec = np.radians(df["dec"].values)

x = np.cos(dec) * np.cos(ra)
y = np.cos(dec) * np.sin(ra)
z = np.sin(dec)

vectors = np.column_stack((x, y, z))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
np.save(OUTPUT, vectors)

print(f"Saved star vectors to:\n{OUTPUT}")
print(f"Shape = {vectors.shape}")