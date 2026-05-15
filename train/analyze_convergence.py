"""分析训练收敛情况 + 预测"""
import pandas as pd
import numpy as np
from scipy.optimize import curve_fit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.size'] = 11

files = {
    'Baseline COCO': 'weights/baseline/results.csv',
    'Ghost COCO': 'weights/ghost/results.csv',
    'Ghost-Lite COCO': 'weights/ghost-lite/results.csv',
    'Ghost-Lite Obs': 'weights/障碍物 Ghost-Lite/results.csv',
    'Ghost-Lite+ECA Obs': 'weights/障碍物 Ghost-Lite+ECA/results.csv',
}

# 对数收敛模型: mAP = a - b * exp(-c * epoch)
def log_model(x, a, b, c):
    return a - b * np.exp(-c * x)

print("=" * 70)
print(f"{'模型':<20s} {'epochs':>6s} {'当前mAP50':>10s} {'预测收敛mAP50':>14s} {'还需轮数':>8s}")
print("-" * 70)

projections = {}

for name, path in files.items():
    df = pd.read_csv(path)
    df = df.dropna(subset=['metrics/mAP50(B)'])
    epochs = np.array(df['epoch'])
    mAP50 = np.array(df['metrics/mAP50(B)'])

    current = mAP50[-1]
    n_epochs = len(epochs)

    # 用对数模型拟合预测收敛
    try:
        p0 = [mAP50[-1] * 1.1, mAP50[-1] - mAP50[0], 0.05]
        popt, _ = curve_fit(log_model, epochs, mAP50, p0=p0, maxfev=5000)
        predicted = popt[0]  # 收敛值 a
        # 达到 95% 收敛需要的 epoch
        conv_epoch = int(-np.log(0.05 * (popt[0] - mAP50[0]) / popt[1]) / popt[2]) if popt[2] > 0 else n_epochs
        needed = max(0, conv_epoch - n_epochs)
        projections[name] = (current, predicted, needed, conv_epoch)
        print(f"{name:<20s} {n_epochs:>6d} {current:>10.4f} {predicted:>14.4f} {needed:>8d}")
    except:
        print(f"{name:<20s} {n_epochs:>6d} {current:>10.4f} {'拟合失败':>14s}")

print("-" * 70)

# 预测图
fig, axes = plt.subplots(2, 3, figsize=(15, 9))
axes = axes.flatten()

for idx, (name, path) in enumerate(files.items()):
    ax = axes[idx]
    df = pd.read_csv(path)
    df = df.dropna(subset=['metrics/mAP50(B)'])
    epochs = np.array(df['epoch'])
    mAP50 = np.array(df['metrics/mAP50(B)'])

    ax.plot(epochs, mAP50, 'b.-', markersize=3, label='Actual')

    # 拟合曲线
    if name in projections:
        try:
            p0 = [mAP50[-1] * 1.1, mAP50[-1] - mAP50[0], 0.05]
            popt, _ = curve_fit(log_model, epochs, mAP50, p0=p0, maxfev=5000)
            ext = np.arange(1, max(epochs) + projections[name][2] + 5)
            pred = log_model(ext, *popt)
            ax.plot(ext, pred, 'r--', linewidth=1, alpha=0.7, label='Predicted')
            ax.axhline(popt[0], color='gray', linestyle=':', alpha=0.5)
            ax.text(0.6, 0.15, f'Converge: {popt[0]:.4f}\nNeed: {projections[name][3]} epochs',
                    transform=ax.transAxes, fontsize=9, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        except:
            pass

    ax.set_title(name, fontsize=10)
    ax.set_xlabel('Epoch'); ax.set_ylabel('mAP@50')
    ax.grid(alpha=0.3); ax.legend(fontsize=8)

# 最后一个 subplot 放参数量对比
ax = axes[-1]
models = ['Baseline\n(YOLOv8n)', 'Ghost', 'Ghost-Lite']
params = [3.16, 1.87, 0.82]
colors = ['#2196F3', '#FF9800', '#4CAF50']
bars = ax.bar(models, params, color=colors)
for bar, v in zip(bars, params):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.05, f'{v}M', ha='center', fontweight='bold')
ax.set_ylabel('Parameters (M)'); ax.set_title('Model Size')
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('weights/convergence_prediction.png', dpi=200)
print("\nSaved: weights/convergence_prediction.png")
