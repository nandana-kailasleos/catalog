"""
camera.py

High-fidelity camera model for the Daylight Star Tracker simulator.

Defines camera geometry, optics, detector characteristics and
realistic sensor parameters.

Pipeline

Catalog Stars
      │
Projection
      │
Camera Model
      │
Pixel Coordinates
"""

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import FOCAL_LENGTH_PX

@dataclass
class Camera:
    """
    High-fidelity SWIR camera model.
    """

    # -----------------------------------------------------
    # Image Sensor
    # -----------------------------------------------------

    width: int = 1024
    height: int = 1024

    pixel_size: float = 15e-6          # 15 µm
    focal_length: float = 0.085        # 85 mm

    # -----------------------------------------------------
    # Optical System
    # -----------------------------------------------------

    aperture_diameter: float = 0.050   # 50 mm
    optical_transmission: float = 0.85

    # -----------------------------------------------------
    # Detector
    # -----------------------------------------------------

    exposure_time: float = 0.020       # 20 ms

    quantum_efficiency: float = 0.82

    gain: float = 2.5                  # electrons/DN

    full_well: int = 80000             # electrons

    bit_depth: int = 14

    read_noise: float = 15.0           # electrons RMS

    dark_current: float = 120.0        # electrons/sec/pixel

    temperature: float = 293.15        # Kelvin (20°C)

    # -----------------------------------------------------
    # NEW Detector Realism Parameters
    # -----------------------------------------------------

    # Pixel Response Non-Uniformity (1%)
    prnu_sigma: float = 0.01

    # Fixed Pattern Noise (0.5%)
    fpn_sigma: float = 0.005

    # Hot pixel probability
    hot_pixel_probability: float = 0.00005

    # Hot pixel gain
    hot_pixel_gain: float = 8.0

    # -----------------------------------------------------

    def __post_init__(self):

        self.cx = self.width / 2.0
        self.cy = self.height / 2.0

        # Use the same focal length everywhere in the project
        self.fx = float(FOCAL_LENGTH_PX)
        self.fy = float(FOCAL_LENGTH_PX)

        # Keep physical focal length consistent
        self.focal_length = self.fx * self.pixel_size

        self.K = np.array(
            [
                [self.fx, 0.0, self.cx],
                [0.0, self.fy, self.cy],
                [0.0, 0.0, 1.0],
            ],
            dtype=np.float64,
        )

        self.aperture_area = (
            np.pi *
            (self.aperture_diameter / 2.0) ** 2
        )

        self.max_adc = (2 ** self.bit_depth) - 1

    # -----------------------------------------------------
    # Field of View
    # -----------------------------------------------------

    @property
    def horizontal_fov(self):

        return np.degrees(
            2.0 *
            np.arctan(
                (self.width * self.pixel_size) /
                (2.0 * self.focal_length)
            )
        )

    @property
    def vertical_fov(self):

        return np.degrees(
            2.0 *
            np.arctan(
                (self.height * self.pixel_size) /
                (2.0 * self.focal_length)
            )
        )

    @property
    def diagonal_fov(self):

        diagonal = (
            np.sqrt(self.width ** 2 + self.height ** 2)
            * self.pixel_size
        )

        return np.degrees(
            2.0 *
            np.arctan(
                diagonal /
                (2.0 * self.focal_length)
            )
        )

    # -----------------------------------------------------
    # Pixel ↔ Metric
    # -----------------------------------------------------

    def pixel_to_metric(self, x, y):

        xm = (x - self.cx) * self.pixel_size
        ym = (y - self.cy) * self.pixel_size

        return xm, ym

    def metric_to_pixel(self, xm, ym):

        x = xm / self.pixel_size + self.cx
        y = ym / self.pixel_size + self.cy

        return x, y

    # -----------------------------------------------------
    # Camera Information
    # -----------------------------------------------------

    def info(self):

        print("=" * 60)
        print("DAYLIGHT SWIR STAR TRACKER CAMERA")
        print("=" * 60)

        print(f"Resolution            : {self.width} x {self.height}")
        print(f"Pixel Size            : {self.pixel_size*1e6:.2f} µm")
        print(f"Focal Length          : {self.focal_length*1000:.1f} mm")
        print(f"Aperture Diameter     : {self.aperture_diameter*1000:.1f} mm")
        print(f"Aperture Area         : {self.aperture_area*1e4:.3f} cm²")
        print(f"Exposure Time         : {self.exposure_time*1000:.1f} ms")
        print(f"Optical Transmission  : {self.optical_transmission:.2f}")
        print(f"Quantum Efficiency    : {self.quantum_efficiency:.2f}")
        print(f"Gain                  : {self.gain}")
        print(f"ADC Bit Depth         : {self.bit_depth}")
        print(f"Full Well Capacity    : {self.full_well}")
        print(f"Read Noise            : {self.read_noise:.2f} e-")
        print(f"Dark Current          : {self.dark_current:.2f} e-/sec")
        print(f"Temperature           : {self.temperature:.2f} K")

        print("\nDetector Realism")
        print("---------------------------")
        print(f"PRNU Sigma            : {self.prnu_sigma*100:.2f}%")
        print(f"FPN Sigma             : {self.fpn_sigma*100:.2f}%")
        print(f"Hot Pixel Probability : {self.hot_pixel_probability}")
        print(f"Hot Pixel Gain        : {self.hot_pixel_gain:.1f}")

        print("\nField of View")
        print("---------------------------")
        print(f"Horizontal FOV        : {self.horizontal_fov:.3f}°")
        print(f"Vertical FOV          : {self.vertical_fov:.3f}°")
        print(f"Diagonal FOV          : {self.diagonal_fov:.3f}°")

        print("\nIntrinsic Matrix\n")
        print(self.K)

        print("=" * 60)


# -----------------------------------------------------
# Default Camera
# -----------------------------------------------------

camera = Camera()


# -----------------------------------------------------
# Self Test
# -----------------------------------------------------

if __name__ == "__main__":

    cam = Camera()

    cam.info()

    x, y = 650, 520

    xm, ym = cam.pixel_to_metric(x, y)

    print("\nPixel -> Metric")
    print(xm, ym)

    xx, yy = cam.metric_to_pixel(xm, ym)

    print("\nMetric -> Pixel")
    print(xx, yy)