import numpy as np
from runtime.kvector_search import search_angle

pairs = np.load('database/kvector_pairs.npy', allow_pickle=True)
angles = np.load('database/kvector_angles.npy')

i = len(angles) // 2
true_angle_deg = np.degrees(angles[i])
truth = (int(pairs[i][0]), int(pairs[i][1]))
print(f'Query angle: {true_angle_deg:.6f} deg, ground truth pair: {truth}')

matches = search_angle(true_angle_deg, tolerance_deg=0.05)
print(f'Matches found: {len(matches)}')
for m in matches:
    hit = set((m[0], m[1])) == set(truth)
    print(' ', m, 'CORRECT' if hit else '')