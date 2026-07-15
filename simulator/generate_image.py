"""
generate_image.py

High-Fidelity Daylight SWIR Image Generator

Pipeline

Catalog
    ↓
Projection
    ↓
Physical Optics
    ↓
Atmosphere
    ↓
Detector
    ↓
Normalization
    ↓
PNG + NPY
"""

from pathlib import Path

import imageio.v2 as imageio
import matplotlib.pyplot as plt
import numpy as np

from simulator.camera import Camera
from simulator.projection import project_catalog
from simulator.optics import render_optics
from simulator.atmosphere import apply_atmosphere
from simulator.detector import SWIRDetector

ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = ROOT / "images"
OUTPUT_DIR.mkdir(exist_ok=True)

PNG16 = OUTPUT_DIR / "simulated_daylight.png"
PNG8 = OUTPUT_DIR / "simulated_daylight_8bit.png"
NPY = OUTPUT_DIR / "simulated_daylight.npy"


# ============================================================
# Display normalization
# ============================================================

def normalize_to_uint8(image):

    image = image.astype(np.float32)

    p1 = np.percentile(image, 1)
    p99 = np.percentile(image, 99.8)

    image = np.clip(image, p1, p99)

    image -= image.min()

    if image.max() > 0:
        image /= image.max()

    image *= 255

    return image.astype(np.uint8)


# ============================================================
# Generate simulated image
# ============================================================

def generate(randomize=False):

    print("=" * 60)
    print("DAYLIGHT SWIR IMAGE GENERATOR")
    print("=" * 60)

    camera = Camera()

    # --------------------------------------------------------
    # Monte Carlo randomization
    # --------------------------------------------------------

    if randomize:

        transmission = np.random.uniform(0.88, 0.95)

        daylight_background = np.random.uniform(80.0, 250.0)

        haze_strength = np.random.uniform(0.010, 0.025)

        turbulence_sigma = np.random.uniform(0.001, 0.010)

        read_noise = np.random.uniform(10.0, 25.0)

        exposure_time = np.random.uniform(0.010, 0.040)

    else:

        transmission = 0.92

        daylight_background = 120.0

        haze_strength = 0.015

        turbulence_sigma = 0.003

        read_noise = camera.read_noise

        exposure_time = camera.exposure_time

    camera.read_noise = read_noise
    camera.exposure_time = exposure_time

    # --------------------------------------------------------
    # Projection
    # --------------------------------------------------------

    print("\nProjecting stars...")

    visible = project_catalog(camera)

    print(f"Visible stars : {len(visible)}")

    # --------------------------------------------------------
    # Physical Optics
    # --------------------------------------------------------

    print("\nRendering optics...")

    optical = render_optics(
        visible,
        camera,
        psf_sigma=1.5,
    )

    # --------------------------------------------------------
    # Atmosphere
    # --------------------------------------------------------

    print("\nApplying atmosphere...")

    atmosphere = apply_atmosphere(
        optical,
        transmission=transmission,
        daylight_background=daylight_background,
        haze_strength=haze_strength,
        turbulence_sigma=turbulence_sigma,
    )

    # --------------------------------------------------------
    # Detector
    # --------------------------------------------------------

    print("\nSimulating detector...")

    detector = SWIRDetector(
        quantum_efficiency=camera.quantum_efficiency,
        gain=camera.gain,
        full_well=camera.full_well,
        bit_depth=camera.bit_depth,
        read_noise=read_noise,
        dark_current=camera.dark_current,
        exposure_time=exposure_time,
    )

    detector_image = detector.capture(atmosphere)

    # --------------------------------------------------------
    # Normalize
    # --------------------------------------------------------

    print("\nApplying normalization...")

    image8 = normalize_to_uint8(detector_image)

    # --------------------------------------------------------
    # Save Outputs
    # --------------------------------------------------------

    print("\nSaving outputs...")

    imageio.imwrite(PNG16, detector_image)
    imageio.imwrite(PNG8, image8)
    np.save(NPY, detector_image)

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print("SIMULATION COMPLETE")
    print("=" * 60)

    print(f"Output 16-bit : {PNG16}")
    print(f"Output 8-bit  : {PNG8}")
    print(f"Output NPY    : {NPY}")

    print()
    print(f"Datatype      : {detector_image.dtype}")
    print(f"Shape         : {detector_image.shape}")
    print(f"Minimum DN    : {detector_image.min()}")
    print(f"Maximum DN    : {detector_image.max()}")
    print(f"Mean DN       : {detector_image.mean():.2f}")

    # --------------------------------------------------------
    # Display
    # --------------------------------------------------------

    plt.figure(figsize=(8, 8))

    plt.imshow(
        image8,
        cmap="gray",
        origin="lower",
    )

    plt.title("Simulated Daylight SWIR Image")

    plt.axis("off")

    plt.tight_layout()

    plt.show()

    return detector_image


# ============================================================
# Main
# ============================================================

if __name__ == "__main__":

    generate(randomize=False)