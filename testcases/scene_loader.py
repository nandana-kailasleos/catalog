from pathlib import Path

import pandas as pd
import numpy as np


# ============================================================
# Paths
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_FILE = ROOT / "testcases" / "FullSky_2degSep_TestCases.xlsx"


# ============================================================
# Load Excel
# ============================================================

def load_testcases(filename=DEFAULT_FILE):

    filename = Path(filename)

    if not filename.exists():
        raise FileNotFoundError(filename)

    df = pd.read_excel(filename)

    df.columns = [str(c).strip() for c in df.columns]

    return df


# ============================================================
# Find Column
# ============================================================

def find_column(df, names):

    for n in names:

        if n in df.columns:
            return n

    raise RuntimeError(
        f"None of these columns found: {names}"
    )


# ============================================================
# Read All Scenes
# ============================================================

def read_scenes(filename=DEFAULT_FILE):

    df = load_testcases(filename)

    scene_col = find_column(
        df,
        [
            "Scene",
            "SCENE",
            "Scene No",
            "Scene_ID",
        ],
    )

    pixel_col = find_column(
        df,
        [
            "Pixel",
            "pixel",
            "Column",
            "X",
        ],
    )

    line_col = find_column(
        df,
        [
            "Line",
            "line",
            "Row",
            "Y",
        ],
    )

    mag_col = find_column(
        df,
        [
            "Magnitude",
            "Mag",
            "mag",
            "Kmag",
            "k_m",
        ],
    )

    scenes = {}

    for scene_id, group in df.groupby(scene_col):

        stars = []

        for _, row in group.iterrows():

            stars.append({

                "pixel": float(row[pixel_col]),

                "line": float(row[line_col]),

                "magnitude": float(row[mag_col])

            })

        scenes[int(scene_id)] = stars

    return scenes


# ============================================================
# Read One Scene
# ============================================================

def read_scene(scene_number, filename=DEFAULT_FILE):

    scenes = read_scenes(filename)

    if scene_number not in scenes:

        raise ValueError(
            f"Scene {scene_number} not found."
        )

    return scenes[scene_number]


# ============================================================
# Convert Scene to Arrays
# ============================================================

def scene_arrays(scene):

    pixels = np.array(
        [s["pixel"] for s in scene],
        dtype=np.float64,
    )

    lines = np.array(
        [s["line"] for s in scene],
        dtype=np.float64,
    )

    magnitudes = np.array(
        [s["magnitude"] for s in scene],
        dtype=np.float64,
    )

    return pixels, lines, magnitudes


# ============================================================
# Summary
# ============================================================

def print_summary(scenes):

    print()

    print("=" * 60)
    print("TEST CASE SUMMARY")
    print("=" * 60)

    print(f"Scenes : {len(scenes)}")

    total = sum(len(v) for v in scenes.values())

    print(f"Total Stars : {total}")

    print()

    for scene in sorted(scenes):

        print(
            f"Scene {scene:3d} : {len(scenes[scene])} stars"
        )


# ============================================================
# Self Test
# ============================================================

if __name__ == "__main__":

    scenes = read_scenes()

    print_summary(scenes)

    first = min(scenes.keys())

    print()

    print("First Scene")

    print("----------------------------")

    for star in scenes[first]:

        print(star)