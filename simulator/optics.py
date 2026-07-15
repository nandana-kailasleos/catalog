"""
optics.py

Physical SWIR Optical Model

Pipeline

Projected Stars
      │
2MASS K Magnitude
      │
Photon Flux
      │
Lens Aperture
      │
Optical Transmission
      │
Exposure Time
      │
Gaussian PSF
      │
Optical Image
"""

import numpy as np

# ============================================================
# Physical Constants
# ============================================================

PLANCK = 6.62607015e-34
LIGHT_SPEED = 2.99792458e8

# SWIR wavelength (K band)
SWIR_WAVELENGTH = 2.2e-6

# Simulation scaling
# (acts as the zero magnitude photon reference)
ZERO_PHOTON_RATE = 1.2e11      # photons/m²/sec


# ============================================================
# Magnitude -> Photon Count
# ============================================================

def magnitude_to_photons(
    magnitude,
    aperture_area,
    exposure_time,
    transmission,
):
    """
    Convert K magnitude to photons collected.

    Parameters
    ----------
    magnitude : float
    aperture_area : m²
    exposure_time : sec
    transmission : optical efficiency

    Returns
    -------
    photons : float
    """

    photon_rate = (
        ZERO_PHOTON_RATE *
        10.0 ** (-0.4 * magnitude)
    )

    photons = (
        photon_rate *
        aperture_area *
        exposure_time *
        transmission
    )

    return photons


# ============================================================
# Gaussian PSF
# ============================================================

def gaussian_psf(
    size=15,
    sigma=1.5,
):

    axis = np.arange(-(size // 2), size // 2 + 1)

    xx, yy = np.meshgrid(axis, axis)

    psf = np.exp(-(xx**2 + yy**2)/(2*sigma*sigma))

    psf /= psf.sum()

    return psf


# ============================================================
# Draw Star
# ============================================================

def draw_psf(
    image,
    x,
    y,
    photons,
    psf,
):

    h, w = image.shape

    r = psf.shape[0] // 2

    xc = int(round(x))
    yc = int(round(y))

    x0 = max(0, xc-r)
    y0 = max(0, yc-r)

    x1 = min(w, xc+r+1)
    y1 = min(h, yc+r+1)

    px0 = r-(xc-x0)
    py0 = r-(yc-y0)

    px1 = px0+(x1-x0)
    py1 = py0+(y1-y0)

    image[
        y0:y1,
        x0:x1
    ] += photons * psf[
        py0:py1,
        px0:px1
    ]


# ============================================================
# Render Image
# ============================================================

def render_optics(
    visible_stars,
    camera,
    psf_sigma=1.5,
):

    image = np.zeros(
        (camera.height, camera.width),
        dtype=np.float32,
    )

    psf = gaussian_psf(
        size=15,
        sigma=psf_sigma,
    )

    total_photons = 0.0

    brightest = 0.0

    for star in visible_stars:

        photons = magnitude_to_photons(

            magnitude=star["mag"],

            aperture_area=camera.aperture_area,

            exposure_time=camera.exposure_time,

            transmission=camera.optical_transmission,

        )

        total_photons += photons

        brightest = max(brightest, photons)

        draw_psf(

            image,

            star["pixel_x"],

            star["pixel_y"],

            photons,

            psf,

        )

    print("="*60)
    print("OPTICAL MODEL")
    print("="*60)
    print(f"Rendered Stars     : {len(visible_stars)}")
    print(f"Total Photons      : {total_photons:.3e}")
    print(f"Brightest Star     : {brightest:.3e}")
    print(f"Peak Pixel Value   : {image.max():.3e}")
    print("="*60)

    return image


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    from simulator.camera import Camera
    from simulator.projection import project_catalog

    camera = Camera()

    stars = project_catalog(camera)

    image = render_optics(
        stars,
        camera,
    )

    print()
    print("Image Statistics")
    print("----------------")
    print("Min :", image.min())
    print("Max :", image.max())
    print("Mean:", image.mean())

    try:

        import matplotlib.pyplot as plt

        plt.figure(figsize=(8,8))

        plt.imshow(
            image,
            cmap="gray",
            origin="lower",
        )

        plt.title("SWIR Optical Image")

        plt.colorbar(label="Photons")

        plt.tight_layout()

        plt.show()

    except Exception:

        print("matplotlib not installed.")