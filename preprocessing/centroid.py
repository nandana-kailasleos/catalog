# ============================================================
# centroid.py — Centroid Extraction
#
# First real-image stage of the pipeline:
#   SWIR Image -> Centroid Extraction -> Unit Vector Generation -> ...
#
# Detects star blobs in a raw SWIR frame and computes sub-pixel,
# intensity-weighted centroids. Built for DAYLIGHT operation: the
# background is bright and can vary spatially (sky glow, vignetting),
# so background is estimated locally rather than as one global level.
# ============================================================

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import (
    CENTROID_SIGMA_THRESH,
    CENTROID_MIN_PIXELS,
    CENTROID_MAX_PIXELS,
    CENTROID_WINDOW_PAD,
)


def estimate_background(image, box_size=51, downsample=4):
    """
    Robust background estimate for a daylight SWIR frame.

    A large median filter tracks slow spatial variation (sky glow,
    vignetting) without being dragged around by individual bright
    star pixels the way a mean filter would be.

    Background varies slowly and smoothly across the frame, so the
    expensive median filter is applied to a downsampled version of
    the image (much cheaper — scipy's generic rank filter cost grows
    with both image size and box area) and then upsampled back to
    full resolution. This gives an equivalent result at a fraction
    of the compute cost.
    """
    if downsample <= 1:
        return ndimage.median_filter(image, size=box_size)

    small = image[::downsample, ::downsample]
    small_box = max(3, box_size // downsample)
    if small_box % 2 == 0:
        small_box += 1  # keep box size odd

    small_bg = ndimage.median_filter(small, size=small_box)

    zoom_factors = (image.shape[0] / small_bg.shape[0],
                     image.shape[1] / small_bg.shape[1])
    background = ndimage.zoom(small_bg, zoom_factors, order=1)

    # zoom can be off by a pixel or two from rounding — crop/pad to match
    background = background[:image.shape[0], :image.shape[1]]
    if background.shape != image.shape:
        padded = np.zeros_like(image)
        padded[:background.shape[0], :background.shape[1]] = background
        # fill any remaining edge with nearest value
        padded[background.shape[0]:, :] = padded[background.shape[0] - 1, :]
        padded[:, background.shape[1]:] = padded[:, background.shape[1] - 1:background.shape[1]]
        background = padded

    return background


def robust_sigma(residual):
    """
    Robust noise estimate via Median Absolute Deviation. Insensitive
    to the handful of bright star pixels sitting in the residual
    image, unlike a plain standard deviation.
    """
    med = np.median(residual)
    mad = np.median(np.abs(residual - med))
    return 1.4826 * mad  # scales MAD to match std for Gaussian noise


def extract_centroids(image,
                       sigma_thresh=None,
                       min_pixels=None,
                       max_pixels=None,
                       window_pad=None,
                       background_box=51):
    """
    Detect star blobs in a SWIR frame and compute sub-pixel,
    intensity-weighted centroids.

    Parameters
    ----------
    image          : 2D array, raw SWIR frame, shape (rows, cols)
    sigma_thresh   : detection threshold, in robust-sigma units above background
    min_pixels     : reject blobs smaller than this (noise specks)
    max_pixels     : reject blobs larger than this (saturated pixels / cosmic rays)
    window_pad     : pixels to pad around each blob's bounding box before
                     computing the weighted centroid — keeps PSF wings that
                     fall below the detection threshold from biasing the result
    background_box : size (px) of the median filter box for background estimation

    Returns
    -------
    Structured array with fields (x, y, flux, npix), sorted brightest-first:
        x, y  — sub-pixel centroid, pixel coordinates
                (x = column, y = row; matches image[y, x] indexing)
        flux  — background-subtracted summed intensity (brightness proxy)
        npix  — number of pixels in the detected blob
    """
    sigma_thresh = CENTROID_SIGMA_THRESH if sigma_thresh is None else sigma_thresh
    min_pixels   = CENTROID_MIN_PIXELS if min_pixels is None else min_pixels
    max_pixels   = CENTROID_MAX_PIXELS if max_pixels is None else max_pixels
    window_pad   = CENTROID_WINDOW_PAD if window_pad is None else window_pad

    image = np.asarray(image, dtype=np.float64)

    # ── Background estimation & subtraction ──────────────────────
    background = estimate_background(image, box_size=background_box)
    residual = image - background

    sigma = robust_sigma(residual)
    if sigma <= 0:
        sigma = 1e-6  # guard against a perfectly flat/synthetic frame

    threshold = sigma_thresh * sigma

    # ── Blob detection ────────────────────────────────────────────
    mask = residual > threshold
    labeled, num_blobs = ndimage.label(mask)

    # find_objects gives each blob's bounding-box slice in a single
    # O(image_size) pass, instead of rescanning the full labeled
    # image with np.where() once per blob (which was O(num_blobs *
    # image_size) — the dominant cost for frames with thousands of
    # noise-speck blobs).
    slices = ndimage.find_objects(labeled)

    results = []

    for blob_id, slc in enumerate(slices, start=1):
        if slc is None:
            continue  # label id not present (can't happen from find_objects, but safe)

        y_slice, x_slice = slc
        sub_labeled = labeled[y_slice, x_slice]
        blob_mask = sub_labeled == blob_id
        npix = int(blob_mask.sum())

        if npix < min_pixels or npix > max_pixels:
            continue  # reject noise specks and saturated/cosmic-ray blobs

        # ── Windowed intensity-weighted centroid ─────────────────
        # Pad the bounding box so PSF wings clipped by the detection
        # threshold still contribute — reduces centroiding bias.
        y0 = max(y_slice.start - window_pad, 0)
        y1 = min(y_slice.stop + window_pad, image.shape[0])
        x0 = max(x_slice.start - window_pad, 0)
        x1 = min(x_slice.stop + window_pad, image.shape[1])

        window = residual[y0:y1, x0:x1]
        window = np.clip(window, 0, None)  # ignore negative noise dips

        total_flux = window.sum()
        if total_flux <= 0:
            continue  # degenerate blob, skip

        yy, xx = np.mgrid[y0:y1, x0:x1]

        x_c = float((xx * window).sum() / total_flux)
        y_c = float((yy * window).sum() / total_flux)

        results.append((x_c, y_c, float(total_flux), int(npix)))

    dtype = [("x", "f8"), ("y", "f8"), ("flux", "f8"), ("npix", "i4")]
    centroids = np.array(results, dtype=dtype)

    # Brightest first — downstream stages (triangle/pyramid search)
    # typically work from the brightest N stars in frame.
    if len(centroids) > 0:
        centroids = centroids[np.argsort(-centroids["flux"])]

    return centroids


if __name__ == "__main__":
    # Self-test: synthetic frame with a few Gaussian-PSF "stars" over
    # a bright, noisy daylight background — no real image needed to
    # sanity-check the extraction math.
    rng = np.random.default_rng(42)

    H, W = 256, 256
    background_level = 500.0   # bright daylight sky background
    read_noise = 8.0

    image = rng.normal(background_level, read_noise, size=(H, W))

    true_stars = [
        (64.3, 48.7, 4000.0),
        (150.1, 200.6, 2500.0),
        (200.0, 90.0, 1500.0),
        (30.0, 220.0, 800.0),
    ]

    yy, xx = np.mgrid[0:H, 0:W]
    psf_sigma = 1.2

    for (x0, y0, amp) in true_stars:
        image += amp * np.exp(-(((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * psf_sigma ** 2)))

    print("Running centroid extraction on synthetic test frame...")
    centroids = extract_centroids(image)

    print(f"Detected {len(centroids)} blobs (expected {len(true_stars)})\n")
    for i, c in enumerate(centroids):
        print(f"  {i+1}. x={c['x']:.3f}  y={c['y']:.3f}  flux={c['flux']:.1f}  npix={c['npix']}")

    print("\nTrue star positions:")
    for (x0, y0, amp) in sorted(true_stars, key=lambda s: -s[2]):
        print(f"  x={x0:.3f}  y={y0:.3f}  amp={amp:.1f}")
