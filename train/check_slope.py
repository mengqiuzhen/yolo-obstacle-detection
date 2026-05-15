"""检查各模型最后10轮的mAP增长趋势"""
import pandas as pd
import numpy as np

files = {
    'Baseline COCO (100ep)': 'weights/baseline/results.csv',
    'Ghost COCO (30ep)': 'weights/ghost/results.csv',
    'Ghost-Lite COCO (30ep)': 'weights/ghost-lite/results.csv',
    'Ghost-Lite Obs (50ep)': 'weights/障碍物 Ghost-Lite/results.csv',
    'Ghost-Lite+ECA Obs (50ep)': 'weights/障碍物 Ghost-Lite+ECA/results.csv',
}

print(f"{'Model':<25s} {'Epochs':>6s} {'Final mAP50':>11s} {'Last10 Slope':>12s} {'Status':>15s}")
print("-" * 72)

for name, path in files.items():
    df = pd.read_csv(path)
    df = df.dropna(subset=['metrics/mAP50(B)'])
    epochs = len(df)
    mAP50 = df['metrics/mAP50(B)'].values
    mAP95 = df['metrics/mAP50-95(B)'].values

    # Last 10 epochs slope (linear fit)
    last_n = min(10, epochs)
    x = np.arange(last_n)
    y = mAP50[-last_n:]
    slope, intercept = np.polyfit(x, y, 1)

    # Best value achieved
    best_idx = np.argmax(mAP50)
    best_val = mAP50[best_idx]
    best_ep = best_idx + 1

    # Remaining gain estimate
    if slope > 0.001:
        status = "STILL RISING"
    elif slope > 0.0003:
        status = "SLOW RISING"
    else:
        status = "PLATEAU"

    print(f"{name:<25s} {epochs:>6d} {mAP50[-1]:>11.4f} {slope:>12.6f} {status:>15s} "
          f"(best: {best_val:.4f} @ep{best_ep})")

print()
print("Estimated if trained to convergence (linear extrapolation):")
print("-" * 60)
for name, path in files.items():
    df = pd.read_csv(path)
    df = df.dropna(subset=['metrics/mAP50(B)'])
    mAP50 = df['metrics/mAP50(B)'].values
    epochs = len(df)

    last_n = min(10, epochs)
    x = np.arange(last_n)
    y = mAP50[-last_n:]
    slope, _ = np.polyfit(x, y, 1)

    # Rough estimate: if slope > 0, project 20 more epochs
    if slope > 0.0003:
        extra_epochs = min(30, 100 - epochs)
        projected = mAP50[-1] + slope * extra_epochs * 0.5  # decay factor
        print(f"  {name}: {mAP50[-1]:.4f} -> ~{projected:.4f} (if +{extra_epochs} more epochs)")
    else:
        print(f"  {name}: {mAP50[-1]:.4f} (converged)")
