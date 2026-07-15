"""
monte_carlo.py

Monte Carlo Evaluation
"""

import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def monte_carlo_test(
    generate_image_function,
    identify_function,
    trials=1000,
):
    """
    Run Monte Carlo evaluation.
    """

    successes = 0
    failures = 0

    runtimes = []

    attitude_errors = []

    print("=" * 60)
    print("MONTE CARLO TEST")
    print("=" * 60)

    for i in range(trials):

        image = generate_image_function()

        start = time.perf_counter()

        result = identify_function(image)

        runtime = (
            time.perf_counter() - start
        ) * 1000

        runtimes.append(runtime)

        if result is None:

            failures += 1

            continue

        successes += 1

        if "attitude_error" in result:

            attitude_errors.append(
                result["attitude_error"]
            )

    success_rate = (
        successes /
        trials
    ) * 100.0

    avg_runtime = np.mean(runtimes)

    avg_error = (
        np.mean(attitude_errors)
        if len(attitude_errors)
        else 0.0
    )

    print()

    print("=" * 60)

    print("Monte Carlo Results")

    print("=" * 60)

    print(f"Images Tested          : {trials}")

    print(f"Successful IDs         : {successes}")

    print(f"Failures               : {failures}")

    print(f"Success Rate           : {success_rate:.2f}%")

    print(f"Average Runtime        : {avg_runtime:.2f} ms")

    print(f"Average Attitude Error : {avg_error:.4f} deg")

    return {
        "success_rate": success_rate,
        "runtime": avg_runtime,
        "attitude_error": avg_error,
    }


if __name__ == "__main__":

    from simulator.generate_image import generate
    from main import identify_image

    monte_carlo_test(
        generate_image_function=generate,
        identify_function=identify_image,
        trials=100,
    )