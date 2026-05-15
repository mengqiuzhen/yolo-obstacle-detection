"""
AutoDL 训练脚本
  python train_autodl.py                    # 训练全部三个变体
  python train_autodl.py --model baseline   # 仅训练 baseline
"""

import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

# === 环境 ===
os.environ["MPLCONFIGDIR"] = "/root/autodl-tmp/mplconfig"
os.environ["YOLO_CONFIG_DIR"] = "/root/autodl-tmp/ultralytics_config"
Path("/root/autodl-tmp/mplconfig").mkdir(parents=True, exist_ok=True)
Path("/root/autodl-tmp/ultralytics_config").mkdir(parents=True, exist_ok=True)

DATASETS_DIR = "/root/autodl-tmp/datasets"
COCO_DST = Path(DATASETS_DIR) / "coco"
WORK_DIR = Path("/root/autodl-tmp/yolo_training")
WORK_DIR.mkdir(parents=True, exist_ok=True)

# 清理系统盘残留
for p in [Path("/root/datasets"), Path("/root/.cache/ultralytics")]:
    if p.exists():
        shutil.rmtree(str(p), ignore_errors=True)

# 设置 ultralytics datasets 路径
sp = Path("/root/autodl-tmp/ultralytics_config/Ultralytics/settings.json")
sp.parent.mkdir(parents=True, exist_ok=True)
s = json.load(open(sp)) if sp.exists() else {}
s["datasets_dir"] = DATASETS_DIR
json.dump(s, open(sp, "w"))


def setup_coco():
    """从服务器自带 COCO zip 解压图片 + 生成 txt 列表 + 转换标注为 YOLO 格式"""
    coco_src = Path("/autodl-pub/data/COCO2017")
    train_img = COCO_DST / "images" / "train2017"
    val_img = COCO_DST / "images" / "val2017"
    ann_dir = COCO_DST / "annotations" / "annotations"
    train_lbl = COCO_DST / "labels" / "train2017"
    val_lbl = COCO_DST / "labels" / "val2017"

        # 解压图片（zip 内部自带 train2017/ 目录，故解压到 images/ 即可）
    if not train_img.exists():
        print("解压 train2017（18GB，约 5 分钟）...")
        (COCO_DST / "images").mkdir(parents=True, exist_ok=True)
        subprocess.run(["unzip", "-q", "-o", str(coco_src / "train2017.zip"), "-d", str(COCO_DST / "images")],
                       timeout=3600)
    if not val_img.exists():
        print("解压 val2017...")
        (COCO_DST / "images").mkdir(parents=True, exist_ok=True)
        subprocess.run(["unzip", "-q", "-o", str(coco_src / "val2017.zip"), "-d", str(COCO_DST / "images")],
                       timeout=600)
    if not ann_dir.exists():
        print("解压标注...")
        ann_dir.mkdir(parents=True)
        subprocess.run(["unzip", "-q", "-o", str(coco_src / "annotations_trainval2017.zip"), "-d", str(ann_dir)],
                       timeout=300)

    # 生成图片列表文件（使用绝对路径，避免 ultralytics 相对路径解析问题）
    for split in ["train2017", "val2017"]:
        txt_file = COCO_DST / f"{split}.txt"
        lbl_dir = COCO_DST / "labels" / split
        img_dir = COCO_DST / "images" / split
        lines = []
        for lbl in sorted(lbl_dir.glob("*.txt")):
            img = img_dir / f"{lbl.stem}.jpg"
            if img.exists():
                lines.append(str(img))
        txt_file.write_text("\n".join(lines))
        print(f"{split}.txt: {len(lines)} images (绝对路径)")

    # 生成绝对路径 yaml（避免 ultralytics 内置 coco.yaml 相对路径解析问题）
    _write_coco_yaml()

    print("COCO 数据集就绪")


def _write_coco_yaml():
    """生成带绝对路径的 coco 配置 yaml"""
    yaml_path = COCO_DST / "coco_autodl.yaml"
    names = [
        "person","bicycle","car","motorcycle","airplane","bus","train","truck","boat",
        "traffic light","fire hydrant","stop sign","parking meter","bench","bird","cat",
        "dog","horse","sheep","cow","elephant","bear","zebra","giraffe","backpack",
        "umbrella","handbag","tie","suitcase","frisbee","skis","snowboard","sports ball",
        "kite","baseball bat","baseball glove","skateboard","surfboard","tennis racket",
        "bottle","wine glass","cup","fork","knife","spoon","bowl","banana","apple",
        "sandwich","orange","broccoli","carrot","hot dog","pizza","donut","cake","chair",
        "couch","potted plant","bed","dining table","toilet","tv","laptop","mouse",
        "remote","keyboard","cell phone","microwave","oven","toaster","sink",
        "refrigerator","book","clock","vase","scissors","teddy bear","hair drier","toothbrush",
    ]
    yaml_content = f"path: {COCO_DST}\ntrain: train2017.txt\nval: val2017.txt\nnc: 80\nnames:\n"
    for i, n in enumerate(names):
        yaml_content += f"  {i}: {n}\n"
    yaml_path.write_text(yaml_content)
    print(f"数据集配置已生成: {yaml_path}")


# === 训练 ===
from ultralytics import YOLO
import torch

MODELS = {
    "baseline":  ("yolov8n.pt",          "YOLOv8n-Baseline"),
    "ghost":     ("yolov8-ghost.yaml",   "YOLOv8n-Ghost"),
    "ghost_lite":("yolov8_ghost_lite.yaml", "YOLOv8n-Ghost-Lite"),
}

TRAIN_ARGS = dict(epochs=70, imgsz=640, batch=64, device=0, workers=12,
                  patience=15, save=True, exist_ok=True, pretrained=True,
                  optimizer="AdamW", lr0=0.001, cos_lr=True, close_mosaic=10,
                  project=str(WORK_DIR), verbose=True, amp=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, default="all",
                        help="comma-separated: baseline,ghost,ghost_lite or all")
    parser.add_argument("--epochs", type=int, default=70)
    parser.add_argument("--batch", type=int, default=64)
    parser.add_argument("--resume", action="store_true", help="从 last.pt 断点续训")
    args = parser.parse_args()

    if args.model == "all":
        keys = ["baseline", "ghost", "ghost_lite"]
    else:
        keys = [m.strip() for m in args.model.split(",")]
    for k in keys:
        if k not in MODELS:
            print(f"[ERROR] 未知模型: {k}")
            sys.exit(1)

    print(f"PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")

    setup_coco()
    train_args = dict(TRAIN_ARGS)
    train_args.update({"epochs": args.epochs, "batch": args.batch})

    for key in keys:
        config, name = MODELS[key]
        if key == "ghost_lite" and not Path(config).exists():
            print(f"[ERROR] {config} 不存在！请上传 yolov8_ghost_lite.yaml")
            continue
        print(f"\n{'='*60}")
        print(f"Training: {name}")
        print(f"{'='*60}")
        try:
            # 断点续训：先找 last.pt
            ckpt = WORK_DIR / key / "weights" / "last.pt"
            if not ckpt.exists():
                import glob
                # 用 {key}-* 精确匹配，避免 ghost 匹配到 ghost_lite
                for old in sorted(glob.glob(f"/root/runs/detect/{key}-*/weights/last.pt"), reverse=True):
                    ckpt = Path(old)
                    break
            if args.resume and ckpt.exists():
                # 旧 checkpoint 没有 optimizer state，resume=True 会被拒绝
                # 加载权重作为初始化，从头跑 train_args 里设的 epochs
                print(f"加载旧权重: {ckpt}")
                model = YOLO(str(ckpt))
                model.train(data=str(COCO_DST / "coco_autodl.yaml"), name=key, **train_args)
            else:
                if args.resume:
                    print(f"未找到断点 {key}，从头训练")
                model = YOLO(config)
                model.train(data=str(COCO_DST / "coco_autodl.yaml"), name=key, **train_args)
        except Exception as e:
            print(f"[ERROR] {key}: {e}")

    # 对比
    print(f"\n{'='*60}")
    print("训练结果:")
    for key, (_, name) in MODELS.items():
        best = WORK_DIR / key / "weights" / "best.pt"
        if best.exists():
            m = YOLO(str(best))
            p = sum(x.numel() for x in m.model.parameters()) / 1e6
            print(f"  {name}: {p:.2f}M params, weights at {best}")
        else:
            print(f"  {name}: 训练失败")

    print(f"\n权重保存在: {WORK_DIR}")


if __name__ == "__main__":
    main()
