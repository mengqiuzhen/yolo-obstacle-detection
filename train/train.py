"""
训练脚本: 对比 YOLOv8n (baseline) vs Ghost 轻量化变体
可在本地或 Google Colab 运行:
  python train.py                     # 训练所有变体
  python train.py --model baseline    # 仅训练 baseline
"""

import argparse
import os
from pathlib import Path

from ultralytics import YOLO


MODELS = {
    "baseline": {
        "name": "YOLOv8n (Baseline)",
        "config": "yolov8n.pt",
        "description": "原始 YOLOv8n，标准 Conv + C2f 骨干网络",
    },
    "ghost": {
        "name": "YOLOv8n-Ghost",
        "config": "yolov8-ghost.yaml",
        "description": "Ghost Module 轻量化变体: GhostConv + C3Ghost 替换标准卷积",
    },
    "ghost_lite": {
        "name": "YOLOv8n-Ghost-Lite",
        "config": str(Path(__file__).parent / "models" / "yolov8_ghost_lite.yaml"),
        "description": "超轻量变体: Ghost + 缩减通道宽度 ×0.20, 目标移动端部署",
    },
}

# COCO 数据集配置 (使用 ultralytics 内置)
DATA_YAML = "coco.yaml"

# 训练参数
TRAIN_ARGS = {
    "epochs": 100,
    "imgsz": 640,
    "batch": 16,
    "device": "auto",  # GPU if available
    "workers": 4,
    "patience": 20,       # Early stopping
    "save": True,
    "save_period": 10,
    "exist_ok": True,
    "pretrained": True,
    "optimizer": "AdamW",
    "lr0": 0.001,
    "lrf": 0.01,
    "momentum": 0.937,
    "weight_decay": 0.0005,
    "warmup_epochs": 3,
    "warmup_momentum": 0.8,
    "cos_lr": True,
    "close_mosaic": 10,
    "project": "runs/obstacle_detection",
    "verbose": True,
}


def train_model(model_key: str, extra_args: dict | None = None) -> str:
    """训练单个模型变体，返回权重文件路径"""
    cfg = MODELS[model_key]
    args = TRAIN_ARGS.copy()
    if extra_args:
        args.update(extra_args)

    print(f"\n{'='*60}")
    print(f"Training: {cfg['name']}")
    print(f"Config: {cfg['config']}")
    print(f"Description: {cfg['description']}")
    print(f"{'='*60}")

    model = YOLO(cfg["config"])
    args["name"] = model_key
    model.train(data=DATA_YAML, **args)

    weight_path = f"runs/obstacle_detection/{model_key}/weights/best.pt"
    return weight_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["baseline", "ghost", "ghost_lite", "all"],
                        default="all", help="Which model to train (default: all)")
    parser.add_argument("--epochs", type=int, default=TRAIN_ARGS["epochs"])
    parser.add_argument("--batch", type=int, default=TRAIN_ARGS["batch"])
    parser.add_argument("--device", type=str, default="auto")
    args_cli = parser.parse_args()

    extra = {
        "epochs": args_cli.epochs,
        "batch": args_cli.batch,
        "device": args_cli.device,
    }

    if args_cli.model == "all":
        for key in MODELS:
            try:
                train_model(key, extra)
            except Exception as e:
                print(f"[ERROR] {key} training failed: {e}")
    else:
        train_model(args_cli.model, extra)

    print("\n训练完成！运行 compare.py 生成对比实验数据。")


if __name__ == "__main__":
    main()
