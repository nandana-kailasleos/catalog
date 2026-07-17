import os
import pandas as pd
from runtime.run_pipeline import run_pipeline  # your existing pipeline entry point

EXCEL_FILE = 'testcases/FullSky_2degSep_TestCases.xlsx'
IMAGE_DIR = 'testcases/generated_images'

df = pd.read_excel(EXCEL_FILE)

total_correct = 0
total_stars = 0
passed = 0
failed = 0

for scene_id, group in df.groupby('SceneNo'):
    image_path = os.path.join(IMAGE_DIR, f'scene_{int(scene_id):04d}.png')

    expected_ids = set(group['Star ID'].astype(int).tolist())

    result = run_pipeline(image_path)  # Should return a list of dicts
    detected_ids = set(int(r['star_id']) for r in result)

    correct = len(expected_ids & detected_ids)
    accuracy = 100.0 * correct / len(expected_ids)

    total_correct += correct
    total_stars += len(expected_ids)

    if correct == len(expected_ids):
        passed += 1
        status = 'PASS'
    else:
        failed += 1
        status = 'FAIL'

    print('=' * 60)
    print(f'Scene {scene_id}  [{status}]')
    print(f'Expected IDs : {sorted(expected_ids)}')
    print(f'Detected IDs : {sorted(detected_ids)}')
    print(f'Correct      : {correct}/{len(expected_ids)}')
    print(f'Accuracy     : {accuracy:.2f}%')

print('\n' + '=' * 60)
print('OVERALL SUMMARY')
print('=' * 60)
print(f'Passed scenes : {passed}')
print(f'Failed scenes : {failed}')
print(f'Total stars   : {total_stars}')
print(f'Correct IDs   : {total_correct}')
print(f'Overall Acc   : {100.0 * total_correct / total_stars:.2f}%')