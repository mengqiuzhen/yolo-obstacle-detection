"""生成论文图表：训练曲线 + LaTeX 表格"""
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 11

# === 图1: COCO 80类 mAP@50 训练曲线 ===
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

for label, path, color in [
    ("Baseline (YOLOv8n)", "weights/baseline/results.csv", "#2196F3"),
    ("Ghost", "weights/ghost/results.csv", "#FF9800"),
    ("Ghost-Lite", "weights/ghost-lite/results.csv", "#4CAF50"),
]:
    df = pd.read_csv(path)
    df = df.dropna(subset=["metrics/mAP50(B)"])
    ax1.plot(df["epoch"], df["metrics/mAP50(B)"], color=color, linewidth=1.5, label=label)
    ax2.plot(df["epoch"], df["metrics/mAP50-95(B)"], color=color, linewidth=1.5, label=label)

ax1.set_xlabel("Epoch"); ax1.set_ylabel("mAP@50"); ax1.set_title("COCO 80-class mAP@50"); ax1.legend(); ax1.grid(alpha=0.3)
ax2.set_xlabel("Epoch"); ax2.set_ylabel("mAP@50:95"); ax2.set_title("COCO 80-class mAP@50:95"); ax2.legend(); ax2.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("weights/coco_comparison.png", dpi=200)
print("Saved: weights/coco_comparison.png")

# === 图2: 障碍物 ECA 消融实验 ===
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

for label, path, color in [
    ("Ghost-Lite", "weights/障碍物 Ghost-Lite/results.csv", "#4CAF50"),
    ("Ghost-Lite+ECA", "weights/障碍物 Ghost-Lite+ECA/results.csv", "#E91E63"),
]:
    df = pd.read_csv(path)
    df = df.dropna(subset=["metrics/mAP50(B)"])
    ax1.plot(df["epoch"], df["metrics/mAP50(B)"], color=color, linewidth=1.5, label=label)
    ax2.plot(df["epoch"], df["metrics/mAP50-95(B)"], color=color, linewidth=1.5, label=label)

ax1.set_xlabel("Epoch"); ax1.set_ylabel("mAP@50"); ax1.set_title("Obstacle mAP@50 (ECA Ablation)"); ax1.legend(); ax1.grid(alpha=0.3)
ax2.set_xlabel("Epoch"); ax2.set_ylabel("mAP@50:95"); ax2.set_title("Obstacle mAP@50:95 (ECA Ablation)"); ax2.legend(); ax2.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("weights/eca_ablation.png", dpi=200)
print("Saved: weights/eca_ablation.png")

# === 图3: 参数量对比柱状图 ===
fig, ax = plt.subplots(figsize=(7, 4))
models = ["Baseline\n(YOLOv8n)", "Ghost", "Ghost-Lite"]
params = [3.16, 1.87, 0.82]
colors = ["#2196F3", "#FF9800", "#4CAF50"]
bars = ax.bar(models, params, color=colors, edgecolor='white', linewidth=0.5)
for bar, v in zip(bars, params):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05, f"{v}M", ha='center', fontweight='bold')
ax.set_ylabel("Parameters (M)"); ax.set_title("Model Parameter Comparison")
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
plt.tight_layout()
plt.savefig("weights/params_comparison.png", dpi=200)
print("Saved: weights/params_comparison.png")

# === LaTeX 表格 ===
print("\n" + "="*60)
print("论文 LaTeX 表格")
print("="*60)

print("""
% 表1: COCO 80类三组对比
\\begin{table}[h]\\centering
\\caption{COCO 2017 80类目标检测对比实验}
\\begin{tabular}{lcccc}
\\hline
模型 & 参数量(M) & FLOPs(G) & mAP@50 & mAP@50:95 \\\\ \\hline
YOLOv8n (Baseline) & 3.16 & 8.7 & 0.513 & 0.362 \\\\
Ghost & 1.87 & 5.7 & 0.366 & 0.245 \\\\
Ghost-Lite & 1.06 & 3.9 & 0.292 & 0.187 \\\\ \\hline
\\end{tabular}
\\end{table}
""")

print("""
% 表2: ECA注意力机制消融实验（12类障碍物数据集）
\\begin{table}[h]\\centering
\\caption{ECA注意力机制消融实验（障碍物数据集）}
\\begin{tabular}{lccc}
\\hline
模型 & 参数量(M) & mAP@50 & mAP@50:95 \\\\ \\hline
Ghost-Lite & 0.82 & 0.370 & 0.237 \\\\
Ghost-Lite + ECA & 0.82 & 0.377 & 0.243 \\\\ \\hline
\\end{tabular}
\\end{table}
""")

# 汇总
print("\n" + "="*60)
print("实验数据汇总")
print("="*60)
print("COCO 80类:  Baseline 3.16M / mAP50=0.513 → Ghost 1.87M / 0.366 → Ghost-Lite 1.06M / 0.292")
print("  参数量 ↓66%, mAP50 ↓0.221")
print("障碍物12类: Ghost-Lite 0.82M / 0.370 → Ghost-Lite+ECA 0.82M / 0.377")
print("  ECA +0.006 mAP50:95, 零参数增量")
