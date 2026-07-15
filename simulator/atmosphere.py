# ============================================================
# Physics-Based Atmosphere
# ============================================================

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    ATMOSPHERIC_TRANSMISSION,
    BACKGROUND_DN,
    GRADIENT_STRENGTH,
    HAZE_STRENGTH,
    TURBULENCE_SIGMA,
    VIGNETTING,
    NOISE_SIGMA,
)


def apply_atmosphere(
    optical_image,
    transmission=ATMOSPHERIC_TRANSMISSION,
    daylight_background=BACKGROUND_DN,
    gradient_strength=GRADIENT_STRENGTH,
    haze_strength=HAZE_STRENGTH,
    turbulence_sigma=TURBULENCE_SIGMA,
    vignetting=VIGNETTING,
    noise_sigma=NOISE_SIGMA,
):
    """
    High-fidelity daylight SWIR atmospheric model.

    Parameters
    ----------
    optical_image : ndarray
        Optical image in photons.

    transmission : float
        Beer-Lambert atmospheric transmission.

    daylight_background : float
        Mean daylight SWIR background.

    gradient_strength : float
        Vertical sky brightness gradient.

    haze_strength : float
        Atmospheric haze level.

    turbulence_sigma : float
        Turbulence standard deviation.

    vignetting : float
        Lens vignetting strength.

    noise_sigma : float
        Gaussian sensor/background noise.

    Returns
    -------
    ndarray
        Atmospheric image.
    """

    image = optical_image.astype(np.float32).copy()

    h, w = image.shape

    # --------------------------------------------------------
    # Beer-Lambert transmission
    # --------------------------------------------------------

    image *= transmission

    # --------------------------------------------------------
    # Sky background
    # --------------------------------------------------------

    y = np.linspace(0.0, 1.0, h)

    sky = (
        daylight_background
        + gradient_strength * (1.0 - y)
    )

    sky = np.tile(
        sky[:, None],
        (1, w)
    ).astype(np.float32)

    image += sky

    # --------------------------------------------------------
    # Atmospheric haze
    # --------------------------------------------------------

    haze = image.mean() * haze_strength

    image += haze

    # --------------------------------------------------------
    # Lens vignetting
    # --------------------------------------------------------

    yy, xx = np.indices((h, w))

    cx = w / 2.0
    cy = h / 2.0

    r = np.sqrt(
        (xx - cx) ** 2 +
        (yy - cy) ** 2
    )

    r /= r.max()

    gain = 1.0 - vignetting * (r ** 2)

    image *= gain

    # --------------------------------------------------------
    # Atmospheric turbulence
    # --------------------------------------------------------

    turbulence = np.random.normal(
        loc=1.0,
        scale=turbulence_sigma,
        size=image.shape,
    ).astype(np.float32)

    image *= turbulence

    # --------------------------------------------------------
    # Background/Sensor noise
    # --------------------------------------------------------

    image += np.random.normal(
        0.0,
        noise_sigma,
        image.shape,
    ).astype(np.float32)

    # --------------------------------------------------------
    # Photon shot noise
    # --------------------------------------------------------

    image = np.random.poisson(
        np.clip(image, 0, None)
    ).astype(np.float32)

    return image