"""生成论文图表：训练曲线 + 参数量对比"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os

# 设置中文字体
plt.rcParams['font.family'] = 'SimHei'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.unicode_minus'] = False

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'weights')

# ============================================================
# 图1: COCO 80类 训练曲线对比
# ============================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

data_sets = [
    ("Baseline (YOLOv8n)", "weights/baseline/results.csv", "#2196F3", 100),
    ("Ghost", "weights/ghost/results (5).csv", "#FF9800", 70),
    ("Ghost-Lite", "weights/ghost_lite/results.csv", "#4CAF50", 63),
]

for label, path, color, max_epoch in data_sets:
    full_path = os.path.join(os.path.dirname(__file__), '..', path)
    if not os.path.exists(full_path):
        print(f"WARNING: {full_path} not found, skipping {label}")
        continue
    df = pd.read_csv(full_path)
    df = df.dropna(subset=["metrics/mAP50(B)"])
    ax1.plot(df["epoch"], df["metrics/mAP50(B)"], color=color, linewidth=1.5, label=label)
    ax2.plot(df["epoch"], df["metrics/mAP50-95(B)"], color=color, linewidth=1.5, label=label)

ax1.set_xlabel("Epoch"); ax1.set_ylabel("mAP@50")
ax1.set_title("COCO 80类 mAP@50 训练曲线")
ax1.legend(fontsize=8); ax1.grid(alpha=0.3)
ax2.set_xlabel("Epoch"); ax2.set_ylabel("mAP@50:95")
ax2.set_title("COCO 80类 mAP@50:95 训练曲线")
ax2.legend(fontsize=8); ax2.grid(alpha=0.3)
plt.tight_layout()
output1 = os.path.join(OUTPUT_DIR, "coco_training_curves.png")
plt.savefig(output1, dpi=200, bbox_inches='tight')
print(f"Saved: {output1}")

# ============================================================
# 图2: 障碍物数据集 ECA 消融实验训练曲线
# ============================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

obs_path = os.path.join(os.path.dirname(__file__), '..', 'weights/ghost_lite_obstacle/results.csv')
if os.path.exists(obs_path):
    df = pd.read_csv(obs_path)
    df = df.dropna(subset=["metrics/mAP50(B)"])
    ax1.plot(df["epoch"], df["metrics/mAP50(B)"], color="#4CAF50", linewidth=1.5, label="Ghost-Lite (AdamW)")
    ax2.plot(df["epoch"], df["metrics/mAP50-95(B)"], color="#4CAF50", linewidth=1.5, label="Ghost-Lite (AdamW)")

ax1.set_xlabel("Epoch"); ax1.set_ylabel("mAP@50")
ax1.set_title("障碍物12类 mAP@50 训练曲线")
ax1.legend(fontsize=9); ax1.grid(alpha=0.3)
ax2.set_xlabel("Epoch"); ax2.set_ylabel("mAP@50:95")
ax2.set_title("障碍物12类 mAP@50:95 训练曲线")
ax2.legend(fontsize=9); ax2.grid(alpha=0.3)
plt.tight_layout()
output2 = os.path.join(OUTPUT_DIR, "obstacle_training_curves.png")
plt.savefig(output2, dpi=200, bbox_inches='tight')
print(f"Saved: {output2}")

# ============================================================
# 图3: 参数量 + mAP50 双轴对比柱状图
# ============================================================
fig, ax1 = plt.subplots(figsize=(10, 5))

models = ["Baseline\n(YOLOv8n)", "Ghost", "Ghost-Lite", "Ghost-Lite\n(障碍物)"]
params = [3.16, 1.87, 1.06, 1.06]
map50 = [0.513, 0.400, 0.333, 0.402]
colors = ["#2196F3", "#FF9800", "#4CAF50", "#9C27B0"]

x = range(len(models))
bars = ax1.bar(x, params, color=colors, edgecolor='white', linewidth=0.5, width=0.5)
ax1.set_ylabel("参数量 (M)", fontsize=11)
ax1.set_xticks(x)
ax1.set_xticklabels(models, fontsize=9)

for bar, v in zip(bars, params):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f"{v}M", ha='center', fontweight='bold', fontsize=10)

# mAP50 line on secondary axis
ax2 = ax1.twinx()
ax2.plot(x, map50, 'ro-', markersize=8, linewidth=2, markerfacecolor='red')
ax2.set_ylabel("mAP@50", fontsize=11)
for i, v in enumerate(map50):
    ax2.annotate(f"{v:.3f}", (i, v), textcoords="offset points", xytext=(0, 12),
                 ha='center', fontsize=10, fontweight='bold', color='red')

ax1.set_title("模型参数量与检测精度对比", fontsize=13, fontweight='bold')
ax1.spines['top'].set_visible(False)
plt.tight_layout()
output3 = os.path.join(OUTPUT_DIR, "params_map_comparison.png")
plt.savefig(output3, dpi=200, bbox_inches='tight')
print(f"Saved: {output3}")

# ============================================================
# 图4: 参数量-FLOPs 散点图 (气泡图)
# ============================================================
fig, ax = plt.subplots(figsize=(9, 6))

model_data = [
    ("YOLOv8n\nBaseline", 3.16, 8.9, 0.513, "#2196F3"),
    ("Ghost", 1.87, 5.7, 0.400, "#FF9800"),
    ("Ghost-Lite", 1.06, 3.9, 0.333, "#4CAF50"),
]

for name, p, f, m, c in model_data:
    ax.scatter(p, f, s=400, c=c, edgecolors='white', linewidth=1, zorder=5, alpha=0.85)
    ax.annotate(f"{name}\n{p}M, {f}G\nmAP@50={m:.3f}",
                (p, f), textcoords="offset points", xytext=(0, 18 if name != "Ghost-Lite" else -40),
                ha='center', fontsize=9, fontweight='bold')

ax.set_xlabel("参数量 (M)", fontsize=11)
ax.set_ylabel("FLOPs (G)", fontsize=11)
ax.set_title("模型复杂度对比（气泡面积 ∝ mAP@50）", fontsize=13, fontweight='bold')
ax.grid(alpha=0.2)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
# Add arrow showing "better" direction
ax.annotate("更优", xy=(0.5, 3.5), fontsize=11, color='green', fontweight='bold')
ax.set_xlim(0, 5); ax.set_ylim(2, 11)
plt.tight_layout()
output4 = os.path.join(OUTPUT_DIR, "complexity_comparison.png")
plt.savefig(output4, dpi=200, bbox_inches='tight')
print(f"Saved: {output4}")

print("\n所有论文图表已生成完成！")
