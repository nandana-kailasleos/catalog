print("1. Starting projection.py")

from pathlib import Path
import numpy as np
import pandas as pd

print("2. Imports complete")

from simulator.camera import Camera
print("3. Camera imported")

# ------------------------------------------------------------
# Paths + Catalog Load
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
catalog_path = ROOT / "catalog" / "filtered_catalog.csv"

if not catalog_path.exists():
    raise FileNotFoundError(f"Catalog missing: {catalog_path}")

print("4. Loading catalog...")

CATALOG = pd.read_csv(catalog_path)

print("5. Catalog loaded")

# ------------------------------------------------------------
# Extract arrays
# ------------------------------------------------------------

STAR_VECTORS = CATALOG[["ux", "uy", "uz"]].to_numpy(dtype=np.float64)
STAR_IDS = CATALOG["star_id"].to_numpy()
STAR_NAMES = CATALOG["designation"].to_numpy()
STAR_MAGS = CATALOG["k_m"].to_numpy()

# Normalize vectors (IMPORTANT for stability)
norm = np.linalg.norm(STAR_VECTORS, axis=1, keepdims=True)
STAR_VECTORS = np.divide(STAR_VECTORS, norm,  out=np.zeros_like(STAR_VECTORS), where=norm > 1e-12)

print("6. Arrays created and normalized")


# ------------------------------------------------------------
# Rotation Matrix
# ------------------------------------------------------------

def rotation_matrix(ra_deg, dec_deg, roll_deg=0.0):

    ra = np.radians(ra_deg)
    dec = np.radians(dec_deg)
    roll = np.radians(roll_deg)

    z = np.array([
        np.cos(dec) * np.cos(ra),
        np.cos(dec) * np.sin(ra),
        np.sin(dec)
    ])

    north = np.array([0.0, 0.0, 1.0])

    x = np.cross(north, z)

    # Handle near-singularity
    x_norm = np.linalg.norm(x)
    if x_norm < 1e-8:
        x = np.array([1.0, 0.0, 0.0])
    else:
        x = x / x_norm

    y = np.cross(z, x)
    y = y / np.linalg.norm(y)

    R = np.vstack((x, y, z))

    cr = np.cos(roll)
    sr = np.sin(roll)

    Rroll = np.array([
        [cr, -sr, 0],
        [sr,  cr, 0],
        [0,   0,  1]
    ])

    return Rroll @ R


# ------------------------------------------------------------
# Projection Function
# ------------------------------------------------------------

def project_catalog(
    camera: Camera,
    boresight_ra=290.0,
    boresight_dec=-45.0,
    roll=0.0,
):

    R = rotation_matrix(boresight_ra, boresight_dec, roll)

    # Rotate all stars
    camera_vectors = STAR_VECTORS @ R.T

    # Avoid divide-by-zero instability
    z = camera_vectors[:, 2]
    valid = np.abs(z) > 1e-8

    camera_vectors = camera_vectors[valid]
    ids = STAR_IDS[valid]
    names = STAR_NAMES[valid]
    mags = STAR_MAGS[valid]
    catalog_vectors = STAR_VECTORS[valid]

    # Keep only stars in front of camera
    front = camera_vectors[:, 2] > 0

    camera_vectors = camera_vectors[front]
    ids = ids[front]
    names = names[front]
    mags = mags[front]
    catalog_vectors = catalog_vectors[front]

    # Perspective projection
    x = camera.fx * camera_vectors[:, 0] / camera_vectors[:, 2] + camera.cx
    y = camera.fy * camera_vectors[:, 1] / camera_vectors[:, 2] + camera.cy

    # Keep only inside image frame
    inside = (
        (x >= 0) &
        (x < camera.width) &
        (y >= 0) &
        (y < camera.height)
    )

    x = x[inside]
    y = y[inside]
    ids = ids[inside]
    names = names[inside]
    mags = mags[inside]
    camera_vectors = camera_vectors[inside]
    catalog_vectors = catalog_vectors[inside]

    # Build output (vectorized safe list)
    visible = [
        {
            "star_id": int(ids[i]),
            "designation": str(names[i]),
            "mag": float(mags[i]),
            "pixel_x": float(x[i]),
            "pixel_y": float(y[i]),
            "camera_vector": camera_vectors[i],
            "catalog_vector": catalog_vectors[i],
        }
        for i in range(len(x))
    ]

    return visible


# ------------------------------------------------------------
# Self Test
# ------------------------------------------------------------

if __name__ == "__main__":

    cam = Camera()
    stars = project_catalog(cam)

    print("=" * 60)
    print("FAST PROJECTION TEST")
    print("=" * 60)

    print(f"Catalog Stars : {len(CATALOG)}")
    print(f"Visible Stars : {len(stars)}")
    print()

    for s in stars[:10]:
        print(
            f"{s['designation']:15s}"
            f" ({s['pixel_x']:8.1f}, {s['pixel_y']:8.1f})"
            f"  Mag={s['mag']:.2f}"
        )

    print("\nProjection complete.")