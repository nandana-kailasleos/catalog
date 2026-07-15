import numpy as np


class SWIRDetector:
    """
    High-fidelity SWIR detector model.

    Pipeline

    Optical Photons
            │
    Quantum Efficiency
            │
    PRNU
            │
    Photon Shot Noise
            │
    Dark Current
            │
    Fixed Pattern Noise
            │
    Read Noise
            │
    Hot Pixels
            │
    Electronic Gain
            │
    Full Well Saturation
            │
    ADC Quantization
            │
    uint16 Detector Image
    """

    def __init__(

        self,

        quantum_efficiency=0.82,

        gain=2.5,

        full_well=80000,

        bit_depth=14,

        read_noise=15.0,

        dark_current=120.0,

        exposure_time=0.020,

        prnu_sigma=0.01,

        fpn_sigma=0.005,

        hot_pixel_probability=5e-5,

        hot_pixel_gain=8.0,

    ):

        self.quantum_efficiency = quantum_efficiency

        self.gain = gain

        self.full_well = full_well

        self.bit_depth = bit_depth

        self.read_noise = read_noise

        self.dark_current = dark_current

        self.exposure_time = exposure_time

        self.prnu_sigma = prnu_sigma

        self.fpn_sigma = fpn_sigma

        self.hot_pixel_probability = hot_pixel_probability

        self.hot_pixel_gain = hot_pixel_gain

        self.max_adc = (2 ** bit_depth) - 1

    # --------------------------------------------------
    # Optical photons -> electrons
    # --------------------------------------------------

    def photons_to_electrons(self, photons):

        return photons * self.quantum_efficiency

    # --------------------------------------------------
    # Pixel Response Non Uniformity
    # --------------------------------------------------

    def apply_prnu(self, electrons):

        gain_map = np.random.normal(

            1.0,

            self.prnu_sigma,

            electrons.shape,

        )

        return electrons * gain_map

    # --------------------------------------------------
    # Photon Shot Noise
    # --------------------------------------------------

    def add_shot_noise(self, electrons):

        electrons = np.maximum(

            electrons,

            0.0,

        )

        return np.random.poisson(

            electrons

        ).astype(np.float64)

    # --------------------------------------------------
    # Dark Current
    # --------------------------------------------------

    def add_dark_current(self, electrons):

        dark = (

            self.dark_current *

            self.exposure_time

        )

        dark_noise = np.random.poisson(

            dark,

            electrons.shape,

        )

        return electrons + dark_noise

    # --------------------------------------------------
    # Fixed Pattern Noise
    # --------------------------------------------------

    def add_fixed_pattern_noise(self, electrons):

        fpn = np.random.normal(

            0.0,

            self.fpn_sigma,

            electrons.shape,

        )

        return electrons * (1.0 + fpn)

    # --------------------------------------------------
    # Read Noise
    # --------------------------------------------------

    def add_read_noise(self, electrons):

        noise = np.random.normal(

            0.0,

            self.read_noise,

            electrons.shape,

        )

        return electrons + noise

    # --------------------------------------------------
    # Hot Pixels
    # --------------------------------------------------

    def add_hot_pixels(self, electrons):

        mask = np.random.random(

            electrons.shape

        ) < self.hot_pixel_probability

        electrons[mask] *= self.hot_pixel_gain

        return electrons

    # --------------------------------------------------
    # Gain
    # --------------------------------------------------

    def apply_gain(self, electrons):

        return electrons * self.gain

    # --------------------------------------------------
    # Saturation
    # --------------------------------------------------

    def apply_saturation(self, electrons):

        return np.clip(

            electrons,

            0,

            self.full_well,

        )

    # --------------------------------------------------
    # ADC
    # --------------------------------------------------

    def analog_to_digital(self, electrons):

        adc = (

            electrons /

            self.full_well

        ) * self.max_adc

        adc = np.clip(

            adc,

            0,

            self.max_adc,

        )

        return np.rint(

            adc

        ).astype(np.uint16)
# ----------------------------------------------------
# Complete detector pipeline
# ----------------------------------------------------

    def capture(self, atmospheric_image):

        # ----------------------------------------------
        # Optical photons -> electrons
        # ----------------------------------------------

        electrons = self.photons_to_electrons(
            atmospheric_image
        )

        # ----------------------------------------------
        # Pixel Response Non Uniformity
        # ----------------------------------------------

        electrons = self.apply_prnu(
            electrons
        )

        # ----------------------------------------------
        # Photon Shot Noise
        # ----------------------------------------------

        electrons = self.add_shot_noise(
            electrons
        )

        # ----------------------------------------------
        # Dark Current
        # ----------------------------------------------

        electrons = self.add_dark_current(
            electrons
        )

        # ----------------------------------------------
        # Fixed Pattern Noise
        # ----------------------------------------------

        electrons = self.add_fixed_pattern_noise(
            electrons
        )

        # ----------------------------------------------
        # Read Noise
        # ----------------------------------------------

        electrons = self.add_read_noise(
            electrons
        )

        # ----------------------------------------------
        # Hot Pixels
        # ----------------------------------------------

        electrons = self.add_hot_pixels(
            electrons
        )

        # ----------------------------------------------
        # Gain
        # ----------------------------------------------

        electrons = self.apply_gain(
            electrons
        )

        # ----------------------------------------------
        # Saturation
        # ----------------------------------------------

        electrons = self.apply_saturation(
            electrons
        )

        # ----------------------------------------------
        # ADC
        # ----------------------------------------------

        detector_image = self.analog_to_digital(
            electrons
        )

        return detector_image


# ------------------------------------------------------------
# Self Test
# ------------------------------------------------------------

if __name__ == "__main__":

    from simulator.camera import Camera
    from simulator.projection import project_catalog
    from simulator.optics import render_optics
    from simulator.atmosphere import apply_atmosphere

    cam = Camera()

    print("=" * 60)
    print("HIGH-FIDELITY SWIR DETECTOR TEST")
    print("=" * 60)

    print("\nProjecting stars...")
    stars = project_catalog(cam)

    print(f"Visible Stars : {len(stars)}")

    print("\nRendering optics...")
    optical = render_optics(
        stars,
        cam,
    )

    print("\nApplying atmosphere...")
    atmospheric = apply_atmosphere(
        optical
    )

    detector = SWIRDetector(

        quantum_efficiency=cam.quantum_efficiency,

        gain=cam.gain,

        full_well=cam.full_well,

        bit_depth=cam.bit_depth,

        read_noise=cam.read_noise,

        dark_current=cam.dark_current,

        exposure_time=cam.exposure_time,

        prnu_sigma=cam.prnu_sigma,

        fpn_sigma=cam.fpn_sigma,

        hot_pixel_probability=cam.hot_pixel_probability,

        hot_pixel_gain=cam.hot_pixel_gain,
    )

    detector_image = detector.capture(
        atmospheric
    )

    print("\nImage Statistics")
    print("-" * 30)

    print(f"Shape      : {detector_image.shape}")
    print(f"Datatype   : {detector_image.dtype}")
    print(f"Minimum DN : {detector_image.min()}")
    print(f"Maximum DN : {detector_image.max()}")
    print(f"Mean DN    : {detector_image.mean():.2f}")

    try:

        import matplotlib.pyplot as plt

        plt.figure(figsize=(8,8))

        plt.imshow(
            detector_image,
            cmap="gray",
            origin="lower",
        )

        plt.title("High Fidelity SWIR Detector")

        plt.colorbar(label="DN")

        plt.tight_layout()

        plt.show()

    except Exception:

        print("matplotlib not installed.")