"""
brightness_filter.py

Adaptive Brightness Filtering

Pipeline

Detected Stars
        │
Brightness Statistics
        │
Adaptive Threshold
        │
Brightness Ranking
        │
Filtered Stars
"""

import numpy as np


def brightness_filter(
    centroids,
    sigma_factor=0.75,
    min_stars=8,
    max_stars=30,
):
    """
    Adaptive brightness filtering.

    Parameters
    ----------
    centroids : structured ndarray

    sigma_factor : float

        Threshold = mean + sigma_factor*std

    min_stars : int

    max_stars : int

    Returns
    -------
    Filtered centroids
    """

    if len(centroids) == 0:
        return centroids

    flux = centroids["flux"]

    mean_flux = np.mean(flux)

    std_flux = np.std(flux)

    threshold = mean_flux + sigma_factor * std_flux

    keep = flux >= threshold

    filtered = centroids[keep]

    if len(filtered) < min_stars:

        order = np.argsort(flux)[::-1]

        filtered = centroids[order[:min_stars]]

    elif len(filtered) > max_stars:

        order = np.argsort(filtered["flux"])[::-1]

        filtered = filtered[order[:max_stars]]

    else:

        order = np.argsort(filtered["flux"])[::-1]

        filtered = filtered[order]

    print("=" * 60)
    print("BRIGHTNESS FILTER")
    print("=" * 60)
    print(f"Detected Stars      : {len(centroids)}")
    print(f"Mean Flux           : {mean_flux:.1f}")
    print(f"Std Dev             : {std_flux:.1f}")
    print(f"Adaptive Threshold  : {threshold:.1f}")
    print(f"Stars Selected      : {len(filtered)}")

    return filtered


if __name__ == "__main__":

    dtype = [

        ("x", float),
        ("y", float),
        ("flux", float),

    ]

    stars = np.array(

        [

            (0,0,1000),
            (0,0,1500),
            (0,0,2500),
            (0,0,6000),
            (0,0,8000),
            (0,0,15000),
            (0,0,22000),
            (0,0,40000),

        ],

        dtype=dtype,

    )

    brightness_filter(stars)