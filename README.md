# Daylight Star Identification Using Pyramid and K-Vector Search

A high-fidelity Daylight Star Tracker simulation and identification pipeline developed for spacecraft attitude determination using SWIR imaging.

---

## Overview

This project implements a complete daylight star identification pipeline capable of:

- Simulating daylight SWIR star images
- Detecting stars under daylight conditions
- Identifying stars using Pyramid Search and Mortari's K-Vector algorithm
- Verifying matches using geometric consistency
- Estimating spacecraft attitude using QUEST
- Computing confidence scores
- Evaluating identification performance

---

## Features

### High-Fidelity SWIR Image Simulator

- Physical camera model
- Optical PSF simulation
- Atmospheric transmission
- Daylight background illumination
- Atmospheric turbulence
- Physics-based detector model
- 14-bit SWIR image generation

---

### Image Processing

- Background removal
- Adaptive thresholding
- Centroid extraction
- Star quality filtering
- Brightness-based pre-filtering
- Unit vector generation

---

### Star Identification

For frames with **3 stars**

- Triangle Search

For frames with **4 or more stars**

- Pyramid Search
- Mortari K-Vector Search

---

### Verification

- Polygon Verification
- RANSAC Verification
- Weighted Voting
- Confidence Estimation

---

### Attitude Estimation

- QUEST Algorithm
- Quaternion estimation
- Roll
- Pitch
- Yaw

---

## Project Pipeline

```
SWIR Image
      │
Background Removal
      │
Adaptive Threshold
      │
Centroid Extraction
      │
Star Quality Filter
      │
Brightness Filter
      │
Unit Vectors
      │
Triangle / Pyramid Search
      │
K-Vector Search
      │
Polygon Verification
      │
Weighted Voting
      │
RANSAC Verification
      │
Confidence Estimation
      │
QUEST Algorithm
      │
Spacecraft Attitude
```

---

## Project Structure

```
project/

│
├── algorithms/
│
├── catalog/
│
├── config.py
│
├── data/
│
├── database/
│
├── evaluation/
│
├── images/
│
├── preprocessing/
│
├── runtime/
│
├── simulator/
│
├── main.py
│
└── README.md
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/your-repository.git
```

Create virtual environment

```bash
python -m venv .venv
```

Activate

Windows

```bash
.venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Simulator

Generate a daylight SWIR image

```bash
python -m simulator.generate_image
```

Outputs

```
images/
    simulated_daylight.png
    simulated_daylight_8bit.png
    simulated_daylight.npy
```

---

## Running Identification

```bash
python main.py images/simulated_daylight.png
```

---

## Output

The pipeline reports

- Detected stars
- Filtered stars
- Candidate matches
- Polygon residual
- RANSAC residual
- Confidence score
- Quaternion
- Roll
- Pitch
- Yaw

---

## Evaluation

The project includes

- Identification Accuracy
- Confidence Analysis
- Runtime Measurement
- Monte Carlo Evaluation (optional)

---

## Algorithms Used

- Adaptive Thresholding
- Connected Component Analysis
- Centroid Extraction
- Brightness Ranking
- Triangle Search
- Pyramid Search
- Mortari K-Vector Search
- Polygon Verification
- RANSAC
- Weighted Voting
- QUEST Algorithm

---

## Dependencies

- Python 3.10+
- NumPy
- SciPy
- Pandas
- OpenCV
- ImageIO
- Matplotlib
- Scikit-image

Install using

```bash
pip install -r requirements.txt
```

---

## Results

The simulator generates

- High-fidelity daylight SWIR images
- Accurate star centroids
- Robust geometric identification
- Spacecraft attitude estimation
- Confidence metrics

---

## Future Improvements

- Real SWIR camera datasets
- GPU acceleration
- Extended star catalogs
- On-board FPGA implementation
- Lost-in-space initialization
- Real-time embedded deployment

---

## Author

Nandana

Daylight Star Identification Using Pyramid Search and K-Vector Algorithm

Developed as an ISRO Project.
