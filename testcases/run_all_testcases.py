"""
run_all_testcases.py

Run every scene in FullSky_2degSep_TestCases.xlsx

Input
-----
Pixel
Line
Magnitude

Output
------
Detected Star IDs
PASS / FAIL Report
"""

from pathlib import Path
import numpy as np

from testcases.scene_loader import load_scenes
from preprocessing.pixel_to_vector import pixel_to_vector
from runtime.identify import identify_stars


# -------------------------------------------------------
# Convert Scene to Unit Vectors
# -------------------------------------------------------

def scene_to_vectors(scene):

    vectors = []

    for star in scene:

        x = star["pixel"]
        y = star["line"]

        vectors.append(
            pixel_to_vector(x, y)
        )

    return np.array(vectors)


# -------------------------------------------------------
# Run One Scene
# -------------------------------------------------------

def run_scene(scene_id, scene):

    print("\n" + "=" * 70)
    print(f"SCENE {scene_id}")
    print("=" * 70)

    observed_vectors = scene_to_vectors(scene)

    if len(observed_vectors) < 4:

        print("Less than four stars.")
        print("Triangle mode not implemented.")
        return False

    candidates = identify_stars(observed_vectors)

    if len(candidates) == 0:

        print("No match found.")
        return False

    detected_ids = list(candidates[0]["catalog_ids"])

    expected_ids = [
        s["star_id"]
        for s in scene[:4]
    ]

    print()

    print("Expected IDs")

    print(expected_ids)

    print()

    print("Detected IDs")

    print(detected_ids)

    passed = (
        set(expected_ids)
        ==
        set(detected_ids)
    )

    if passed:

        print("\nPASS")

    else:

        print("\nFAIL")

    return passed


# -------------------------------------------------------
# Main
# -------------------------------------------------------

def main():

    scenes = load_scenes()

    total = 0
    passed = 0

    print("=" * 70)
    print("FULL SKY TEST CASE VALIDATION")
    print("=" * 70)

    for scene_id in sorted(scenes.keys()):

        ok = run_scene(
            scene_id,
            scenes[scene_id]
        )

        total += 1

        if ok:

            passed += 1

    print("\n" + "=" * 70)
    print("FINAL REPORT")
    print("=" * 70)

    print(f"Total Scenes : {total}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {total-passed}")

    if total > 0:

        accuracy = 100.0 * passed / total

    else:

        accuracy = 0.0

    print(f"Accuracy     : {accuracy:.2f}%")

    print("=" * 70)


# -------------------------------------------------------

if __name__ == "__main__":

    main()