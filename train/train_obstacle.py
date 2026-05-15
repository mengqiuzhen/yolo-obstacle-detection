"""
障碍物专项训练脚本（AutoDL 用）

流程:
  1. 从已下载的 COCO 中过滤 12 类障碍物
  2. 训练 Ghost-Lite（你的轻量化设计）
  3. 训练 Ghost-Lite + ECA（你的核心创新：注意力补偿精度）
  4. 对比输出

用法:
  python train_obstacle.py                  # 全流程
  python train_obstacle.py --skip-filter    # COCO已过滤过，跳过过滤步骤
"""

import argparse
import os
import sys
from pathlib import Path

# === 环境修复 ===
os.environ["MPLCONFIGDIR"] = "/root/autodl-tmp/mplconfig"
os.environ["YOLO_CONFIG_DIR"] = "/root/autodl-tmp/ultralytics_config"
Path("/root/autodl-tmp/mplconfig").mkdir(parents=True, exist_ok=True)
Path("/root/autodl-tmp/ultralytics_config").mkdir(parents=True, exist_ok=True)

# 清理系统盘残留
import shutil
for p in [Path("/root/datasets"), Path("/root/.cache/ultralytics")]:
    if p.exists():
        print(f"清理系统盘: {p}")
        shutil.rmtree(str(p), ignore_errors=True)

# 强制 datasets 走数据盘
import json
DATASETS_DIR = "/root/autodl-tmp/datasets"
settings_path = Path("/root/autodl-tmp/ultralytics_config/Ultralytics/settings.json")
settings_path.parent.mkdir(parents=True, exist_ok=True)
settings = {}
if settings_path.exists():
    with open(settings_path) as f:
        settings = json.load(f)
settings["datasets_dir"] = DATASETS_DIR
with open(settings_path, "w") as f:
    json.dump(settings, f)

# AutoDL 自带 COCO2017，解压到 ultralytics 期望的目录结构
COCO_SRC = Path("/autodl-pub/data/COCO2017")
COCO_DST = Path(DATASETS_DIR) / "coco"
TRAIN_DIR = COCO_DST / "images" / "train2017"
VAL_DIR = COCO_DST / "images" / "val2017"
ANN_DIR = COCO_DST / "annotations"

import subprocess
if not TRAIN_DIR.exists():
    print("解压 train2017（18GB）...")
    (COCO_DST / "images").mkdir(parents=True, exist_ok=True)
    subprocess.run(["unzip", "-q", "-o", str(COCO_SRC / "train2017.zip"), "-d", str(COCO_DST / "images")],
                   check=False, timeout=3600)
if not VAL_DIR.exists():
    (COCO_DST / "images").mkdir(parents=True, exist_ok=True)
    subprocess.run(["unzip", "-q", "-o", str(COCO_SRC / "val2017.zip"), "-d", str(COCO_DST / "images")],
                   check=False, timeout=600)
if not ANN_DIR.exists():
    ANN_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(["unzip", "-q", "-o", str(COCO_SRC / "annotations_trainval2017.zip"), "-d", str(ANN_DIR)],
                   check=False, timeout=300)
print("COCO 数据集就绪")

COCO_PATH = Path("/root/autodl-tmp/datasets/coco")
OBSTACLE_PATH = Path("/root/autodl-tmp/obstacle_dataset")
WORK_DIR = Path("/root/autodl-tmp/yolo_training")
WORK_DIR.mkdir(parents=True, exist_ok=True)

# 12 类障碍物（按名称匹配，避免 COCO ID 硬编码错误）
OBSTACLE_NAMES = ["person", "bicycle", "car", "motorcycle", "bus", "truck",
                  "traffic light", "stop sign", "bench", "chair", "dog", "cat"]


def filter_coco():
    """从 COCO 过滤障碍物类别，生成 YOLO 格式数据集"""
    import json, shutil

    print(f"\n{'='*50}")
    print("Step 1: 过滤 COCO → 障碍物数据集 (12类)")
    print(f"{'='*50}")

    for split in ["train2017", "val2017"]:
        ann_file = COCO_PATH / "annotations" / "annotations" / f"instances_{split}.json"
        img_dir = COCO_PATH / "images" / split
        out_img_dir = OBSTACLE_PATH / "images" / split
        out_label_dir = OBSTACLE_PATH / "labels" / split
        out_img_dir.mkdir(parents=True, exist_ok=True)
        out_label_dir.mkdir(parents=True, exist_ok=True)

        if not ann_file.exists():
            print(f"[ERROR] 标注文件不存在: {ann_file}")
            sys.exit(1)

        with open(ann_file) as f:
            coco = json.load(f)

        # 从 JSON 的 categories 中按名称查找真实 COCO ID
        name_to_coco_id = {c["name"]: c["id"] for c in coco["categories"]}
        valid_ids = set()
        name_to_new_id = {}
        for i, name in enumerate(OBSTACLE_NAMES):
            cid = name_to_coco_id.get(name)
            if cid is None:
                print(f"[ERROR] COCO 中找不到类别: {name}")
                sys.exit(1)
            valid_ids.add(cid)
            name_to_new_id[name] = i
        print(f"  目标类别: {list(name_to_new_id.keys())}")
        print(f"  COCO ID → 新 ID: { {cid: name_to_new_id[n] for n, cid in name_to_coco_id.items() if n in name_to_new_id} }")

        img_map = {img["id"]: img for img in coco["images"]}
        valid_anns = [a for a in coco["annotations"] if a["category_id"] in valid_ids]
        coco_id_to_new = {name_to_coco_id[n]: i for n, i in name_to_new_id.items()}
        print(f"  {split}: {len(valid_anns)} 障碍物标注 / {len(coco['annotations'])} 总标注")

        anns_by_image = {}
        for ann in valid_anns:
            anns_by_image.setdefault(ann["image_id"], []).append(ann)

        count = 0
        for img_id, anns in anns_by_image.items():
            img_info = img_map.get(img_id)
            if not img_info:
                continue
            w, h = img_info["width"], img_info["height"]

            lines = []
            for ann in anns:
                bbox = ann["bbox"]
                xc = (bbox[0] + bbox[2] / 2) / w
                yc = (bbox[1] + bbox[3] / 2) / h
                bw = bbox[2] / w
                bh = bbox[3] / h
                cls_id = coco_id_to_new[ann["category_id"]]
                lines.append(f"{cls_id} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")

            label_file = out_label_dir / f"{Path(img_info['file_name']).stem}.txt"
            with open(label_file, "w") as lf:
                lf.write("\n".join(lines))

            src_img = img_dir / img_info["file_name"]
            dst_img = out_img_dir / img_info["file_name"]
            if src_img.exists() and not dst_img.exists():
                shutil.copy2(src_img, dst_img)
            count += 1

        print(f"  {split}: 处理 {count} 张图片")

    # 生成 data.yaml
    yaml_content = f"path: {OBSTACLE_PATH}\ntrain: images/train2017\nval: images/val2017\nnc: {len(OBSTACLE_NAMES)}\nnames:\n"
    for i, n in enumerate(OBSTACLE_NAMES):
        yaml_content += f"  {i}: {n}\n"

    data_yaml = OBSTACLE_PATH / "data.yaml"
    with open(data_yaml, "w") as f:
        f.write(yaml_content)
    print(f"障碍物数据集已生成: {data_yaml}")


def train_ghost_lite(data_yaml: str, resume=False, epochs=50, batch=64):
    """训练 Ghost-Lite（你的轻量化设计）在障碍物数据集上"""
    from ultralytics import YOLO

    print(f"\n{'='*50}")
    print("Step 2: 训练 Ghost-Lite（轻量化设计）on 障碍物数据集")
    print(f"{'='*50}")

    train_args = dict(
        data=data_yaml, epochs=epochs, imgsz=640, batch=batch, device=0, workers=12,
        patience=15, save=True, exist_ok=True, pretrained=True,
        optimizer="AdamW", lr0=0.001, cos_lr=True, close_mosaic=10,
        project=str(WORK_DIR), name="ghost_lite_obstacle", amp=True,
    )

    ckpt = WORK_DIR / "ghost_lite_obstacle" / "weights" / "last.pt"
    if resume and ckpt.exists():
        print(f"加载旧权重: {ckpt}")
        model = YOLO(str(ckpt))
        model.train(**train_args)
    else:
        if resume:
            print("未找到断点，从头训练")
        model = YOLO("yolov8_ghost_lite.yaml")
        model.train(**train_args)


def train_ghost_lite_eca(data_yaml: str, resume=False, epochs=50, batch=64):
    """训练 Ghost-Lite + ECA（核心创新）在障碍物数据集上"""
    from ultralytics import YOLO

    print(f"\n{'='*50}")
    print("Step 3: 训练 Ghost-Lite + ECA（核心创新）on 障碍物数据集")
    print(f"{'='*50}")

    train_args = dict(
        data=data_yaml, epochs=epochs, imgsz=640, batch=batch, device=0, workers=12,
        patience=15, save=True, exist_ok=True, pretrained=True,
        optimizer="AdamW", lr0=0.001, cos_lr=True, close_mosaic=10,
        project=str(WORK_DIR), name="ghost_lite_eca_obstacle", amp=True,
    )

    ckpt = WORK_DIR / "ghost_lite_eca_obstacle" / "weights" / "last.pt"
    if resume and ckpt.exists():
        print(f"加载旧权重: {ckpt}")
        model = YOLO(str(ckpt))
        model.train(**train_args)
    else:
        if resume:
            print("未找到断点，从头训练")

        # 加载模型 + 插入 ECA
        model = YOLO("yolov8_ghost_lite.yaml")

        sys.path.insert(0, str(Path(__file__).parent))
        from eca_module import insert_eca_to_neck
        insert_eca_to_neck(model.model, insert_layers=[12, 15])

        params = sum(p.numel() for p in model.model.parameters()) / 1e6
        print(f"ECA 版参数量: {params:.4f}M（增量 < 0.001M）")

        model.train(**train_args)


def compare():
    """对比 Ghost-Lite vs Ghost-Lite+ECA"""
    from ultralytics import YOLO

    print(f"\n{'='*60}")
    print("Step 4: 对比实验结果")
    print(f"{'='*60}")

    models = {
        "Ghost-Lite (障碍物)": WORK_DIR / "ghost_lite_obstacle" / "weights" / "best.pt",
        "Ghost-Lite+ECA (障碍物)": WORK_DIR / "ghost_lite_eca_obstacle" / "weights" / "best.pt",
    }

    data_yaml = str(OBSTACLE_PATH / "data.yaml")
    results = {}

    for name, path in models.items():
        if not path.exists():
            print(f"SKIP {name}: 权重不存在")
            continue
        m = YOLO(str(path))
        params = sum(p.numel() for p in m.model.parameters()) / 1e6
        metrics = m.val(data=data_yaml, split="val", verbose=False)
        results[name] = {
            "params_M": round(params, 2),
            "mAP50": round(float(metrics.box.map50), 4),
            "mAP50_95": round(float(metrics.box.map), 4),
        }
        print(f"{name}: {params:.2f}M, mAP50={float(metrics.box.map50):.4f}, mAP50-95={float(metrics.box.map):.4f}")

    # 论文表格
    print(f"\n% === 论文 LaTeX 表格 ===")
    print(r"\begin{table}[h]\centering")
    print(r"\caption{ECA注意力机制消融实验（障碍物数据集）}")
    print(r"\begin{tabular}{lccc}\hline")
    print(r"模型 & 参数量(M) & mAP@50 & mAP@50:95 \\ \hline")
    for name, r in results.items():
        print(f"{name} & {r['params_M']:.2f} & {r['mAP50']:.3f} & {r['mAP50_95']:.3f} \\\\")
    print(r"\hline\end{tabular}\end{table}")

    # 精度提升
    if len(results) == 2:
        base = list(results.values())[0]
        eca = list(results.values())[1]
        delta = eca["mAP50_95"] - base["mAP50_95"]
        print(f"\n▲ ECA 带来 mAP@50:95 提升: {delta:+.4f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-filter", action="store_true", help="跳过 COCO 过滤步骤")
    parser.add_argument("--resume", action="store_true", help="从 last.pt 断点续训")
    parser.add_argument("--epochs", type=int, default=50, help="训练轮数（已训50ep，补训设50=总100）")
    parser.add_argument("--batch", type=int, default=64)
    args = parser.parse_args()

    # 需要 eca_module.py 和 yolov8_ghost_lite.yaml 在当前目录
    for f in ["eca_module.py", "yolov8_ghost_lite.yaml"]:
        if not Path(f).exists():
            print(f"[ERROR] {f} 不存在！请从本地上传 train/{f} 到当前目录")
            sys.exit(1)

    if not args.skip_filter:
        filter_coco()

    data_yaml = str(OBSTACLE_PATH / "data.yaml")

    try:
        train_ghost_lite(data_yaml, resume=args.resume, epochs=args.epochs, batch=args.batch)
    except Exception as e:
        print(f"[ERROR] Ghost-Lite 训练失败: {e}")

    try:
        train_ghost_lite_eca(data_yaml, resume=args.resume, epochs=args.epochs, batch=args.batch)
    except Exception as e:
        print(f"[ERROR] Ghost-Lite+ECA 训练失败: {e}")

    compare()

    print(f"\n全部完成！权重保存在: {WORK_DIR}")


if __name__ == "__main__":
    main()
