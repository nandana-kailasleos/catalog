import os
import numpy as np
import pandas as pd
import cv2

EXCEL_FILE = 'testcases/FullSky_2degSep_TestCases.xlsx'
OUT_DIR = 'testcases/generated_images'

os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_excel(EXCEL_FILE)

# Determine image size from Excel
width = int(df['Pixel'].max()) + 50
height = int(df['Line'].max()) + 50

print(f'Image size: {width} x {height}')

for scene_id, group in df.groupby('SceneNo'):
    img = np.zeros((height, width), dtype=np.float32)

    for _, row in group.iterrows():
        x = int(round(row['Pixel']))
        y = int(round(row['Line']))
        mag = row['Magnitude']

        # Brighter star for lower magnitude
        intensity = max(80, 255 - (mag * 30))

        if 0 <= x < width and 0 <= y < height:
            cv2.circle(img, (x, y), 2, intensity, -1)

    # Simulate optics and sensor
    img = cv2.GaussianBlur(img, (9, 9), 2)
    noise = np.random.normal(0, 5, img.shape).astype(np.float32)
    img = np.clip(img + noise, 0, 255).astype(np.uint8)

    filename = os.path.join(OUT_DIR, f'scene_{int(scene_id):04d}.png')
    cv2.imwrite(filename, img)

    if scene_id % 100 == 0:
        print(f'Generated scene {scene_id}')

print('All scene images generated successfully.')