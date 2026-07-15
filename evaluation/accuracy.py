"""
accuracy.py

Identification Accuracy Evaluation
"""

def identification_accuracy(
    detected,
    filtered,
    matched,
    correct,
):
    """
    Compute identification statistics.

    Returns
    -------
    dict
    """

    if detected == 0:
        detection_rate = 0.0
    else:
        detection_rate = filtered / detected * 100.0

    if filtered == 0:
        match_rate = 0.0
    else:
        match_rate = matched / filtered * 100.0

    if matched == 0:
        accuracy = 0.0
    else:
        accuracy = correct / matched * 100.0

    print("\n" + "=" * 60)
    print("IDENTIFICATION ACCURACY")
    print("=" * 60)

    print(f"Detected Stars : {detected}")
    print(f"Filtered Stars : {filtered}")
    print(f"Matched Stars  : {matched}")
    print(f"Correct Matches: {correct}")

    print()

    print(f"Detection Rate : {detection_rate:.2f}%")
    print(f"Match Rate     : {match_rate:.2f}%")
    print(f"Accuracy       : {accuracy:.2f}%")

    return {
        "detected": detected,
        "filtered": filtered,
        "matched": matched,
        "correct": correct,
        "accuracy": accuracy,
    }


if __name__ == "__main__":

    identification_accuracy(
        detected=42,
        filtered=25,
        matched=24,
        correct=24,
    )