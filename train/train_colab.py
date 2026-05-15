# Colab 训练脚本
# 使用方法: 在 Google Colab 中依次执行以下 cell

# ============================================================
# Cell 1: 环境配置
# ============================================================
# !pip install ultralytics

import sys
print("ultralytics 已安装" if "ultralytics" in sys.modules else "正在安装...")

# ============================================================
# Cell 2: 挂载 Google Drive (可选，用于保存权重)
# ============================================================
from google.colab import drive
drive.mount('/content/drive')

# 保存路径
SAVE_DIR = "/content/drive/MyDrive/yolo_models"
import os
os.makedirs(SAVE_DIR, exist_ok=True)

# ============================================================
# Cell 3: 训练 Baseline (YOLOv8n)
# ============================================================
from ultralytics import YOLO

print("Training YOLOv8n Baseline...")
model = YOLO("yolov8n.pt")
results = model.train(
    data="coco.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
    device=0,
    patience=20,
    save=True,
    project=SAVE_DIR,
    name="baseline",
    exist_ok=True,
    pretrained=True,
    optimizer="AdamW",
    lr0=0.001,
    cos_lr=True,
    close_mosaic=10,
)
print("Baseline 训练完成!")
# 保存一份到 weights 目录
model.save(f"{SAVE_DIR}/yolov8n_baseline.pt")

# ============================================================
# Cell 4: 训练 Ghost 变体
# ============================================================
from ultralytics import YOLO

print("Training YOLOv8n-Ghost...")
model = YOLO("yolov8-ghost.yaml")
results = model.train(
    data="coco.yaml",
    epochs=100,
    imgsz=640,
    batch=16,
    device=0,
    patience=20,
    save=True,
    project=SAVE_DIR,
    name="ghost",
    exist_ok=True,
    pretrained=True,
    optimizer="AdamW",
    lr0=0.001,
    cos_lr=True,
    close_mosaic=10,
)
print("Ghost 训练完成!")
model.save(f"{SAVE_DIR}/yolov8n_ghost.pt")

# ============================================================
# Cell 5: 训练 Ghost-Lite 超轻量变体
# ============================================================
from ultralytics import YOLO

print("Training YOLOv8n-Ghost-Lite...")
# 需要先上传 yolov8_ghost_lite.yaml 到 Colab
model = YOLO("yolov8_ghost_lite.yaml")
results = model.train(
    data="coco.yaml",
    epochs=100,
    imgsz=640,
    batch=32,  # 模型小，可以增大 batch
    device=0,
    patience=20,
    save=True,
    project=SAVE_DIR,
    name="ghost_lite",
    exist_ok=True,
    pretrained=True,
    optimizer="AdamW",
    lr0=0.001,
    cos_lr=True,
    close_mosaic=10,
)
print("Ghost-Lite 训练完成!")
model.save(f"{SAVE_DIR}/yolov8n_ghost_lite.pt")

# ============================================================
# Cell 6: 模型对比评估
# ============================================================
from ultralytics import YOLO
import json

models = {
    "YOLOv8n (Baseline)": f"{SAVE_DIR}/baseline/weights/best.pt",
    "YOLOv8n-Ghost":     f"{SAVE_DIR}/ghost/weights/best.pt",
    "YOLOv8n-Ghost-Lite": f"{SAVE_DIR}/ghost_lite/weights/best.pt",
}

results = {}
for name, path in models.items():
    if not os.path.exists(path):
        print(f"SKIP {name}: 权重不存在 ({path})")
        continue

    model = YOLO(path)
    params = sum(p.numel() for p in model.model.parameters()) / 1e6

    print(f"\nEvaluating {name} (params={params:.2f}M)...")
    metrics = model.val(data="coco.yaml", split="val", verbose=False)

    results[name] = {
        "params_M": round(params, 2),
        "mAP50": round(float(metrics.box.map50), 4),
        "mAP50_95": round(float(metrics.box.map), 4),
        "precision": round(float(metrics.box.mp), 4),
        "recall": round(float(metrics.box.mr), 4),
    }

# 打印对比表
print("\n" + "=" * 80)
print("模型对比实验结果")
print("=" * 80)
print(f"{'模型':<24} {'Params(M)':>10} {'mAP@50':>10}  {'mAP@50:95':>10}")
print("-" * 60)

baseline = results.get("YOLOv8n (Baseline)", {})
for name, r in results.items():
    delta = ""
    if baseline and name != "YOLOv8n (Baseline)":
        p_delta = (r["params_M"] - baseline["params_M"]) / baseline["params_M"] * 100
        m_delta = (r["mAP50_95"] - baseline["mAP50_95"]) / baseline["mAP50_95"] * 100
        delta = f" | Params: {p_delta:+.1f}%, mAP: {m_delta:+.2f}%"
    print(f"{name:<24} {r['params_M']:>8.2f}M {r['mAP50']:>8.4f}  {r['mAP50_95']:>10.4f}{delta}")

print("=" * 80)

# 保存结果
with open(f"{SAVE_DIR}/comparison.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print(f"\n结果已保存至: {SAVE_DIR}/comparison.json")
