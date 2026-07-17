"""
validate_results.py

Compare expected Star IDs with detected Star IDs
and generate a PASS / FAIL report.
"""

from pathlib import Path
import pandas as pd


class ValidationReport:

    def __init__(self):

        self.total_scenes = 0
        self.total_expected = 0
        self.total_detected = 0
        self.total_correct = 0

        self.scene_results = []

    # ----------------------------------------------------
    # Validate one scene
    # ----------------------------------------------------

    def validate_scene(
        self,
        scene_id,
        expected_ids,
        detected_ids
    ):

        expected_set = set(expected_ids)
        detected_set = set(detected_ids)

        correct = expected_set.intersection(detected_set)

        passed = expected_set == detected_set

        self.total_scenes += 1
        self.total_expected += len(expected_ids)
        self.total_detected += len(detected_ids)
        self.total_correct += len(correct)

        self.scene_results.append({

            "Scene": scene_id,

            "Expected": expected_ids,

            "Detected": detected_ids,

            "Correct": len(correct),

            "Status": "PASS" if passed else "FAIL"

        })

        return passed

    # ----------------------------------------------------
    # Print Report
    # ----------------------------------------------------

    def print_report(self):

        print("\n")
        print("=" * 70)
        print("FULL SKY VALIDATION REPORT")
        print("=" * 70)

        for result in self.scene_results:

            print()

            print(f"Scene : {result['Scene']}")

            print("Expected IDs")

            print(result["Expected"])

            print()

            print("Detected IDs")

            print(result["Detected"])

            print()

            print(f"Correct Matches : {result['Correct']}")

            print(f"Status          : {result['Status']}")

            print("-" * 70)

        print("\n")
        print("=" * 70)
        print("SUMMARY")
        print("=" * 70)

        print(f"Scenes Tested      : {self.total_scenes}")
        print(f"Expected Stars     : {self.total_expected}")
        print(f"Detected Stars     : {self.total_detected}")
        print(f"Correct Star IDs   : {self.total_correct}")

        if self.total_expected > 0:

            accuracy = (
                self.total_correct /
                self.total_expected
            ) * 100.0

        else:

            accuracy = 0.0

        print(f"Identification Accuracy : {accuracy:.2f}%")

        print("=" * 70)

    # ----------------------------------------------------
    # Save CSV Report
    # ----------------------------------------------------

    def save_csv(
        self,
        filename="results/test_report.csv"
    ):

        Path(filename).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        rows = []

        for r in self.scene_results:

            rows.append({

                "Scene": r["Scene"],

                "Expected_IDs":
                    ",".join(map(str, r["Expected"])),

                "Detected_IDs":
                    ",".join(map(str, r["Detected"])),

                "Correct_Matches":
                    r["Correct"],

                "Status":
                    r["Status"]

            })

        df = pd.DataFrame(rows)

        df.to_csv(
            filename,
            index=False
        )

        print()
        print(f"CSV report saved : {filename}")


# ----------------------------------------------------
# Example
# ----------------------------------------------------

if __name__ == "__main__":

    report = ValidationReport()

    report.validate_scene(

        scene_id=1,

        expected_ids=[101, 202, 303, 404],

        detected_ids=[101, 202, 303, 404]

    )

    report.validate_scene(

        scene_id=2,

        expected_ids=[10, 20, 30, 40],

        detected_ids=[10, 20, 35, 40]

    )

    report.print_report()

    report.save_csv()