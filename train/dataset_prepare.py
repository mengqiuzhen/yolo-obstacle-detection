"""
从 COCO 2017 中筛障害物相关类别，生成过滤后的数据集（YOLO 格式）。
在 Colab 上运行: COCO 数据集已预装在 /content/coco2017（或自动下载）

用法:
  python dataset_prepare.py --coco-path /path/to/coco --output ./obstacle_dataset

筛掉的障碍物类别（动平台场景）:
  person, bicycle, car, motorcycle, bus, truck,
  traffic light, stop sign, bench, chair, dog, cat
"""

import argparse
import json
import os
import shutil
from pathlib import Path

# COCO → 障碍物映射（COCO原ID → 新ID）
OBSTACLE_CLASSES = {
    0:  ("person", 0),
    1:  ("bicycle", 1),
    2:  ("car", 2),
    3:  ("motorcycle", 3),
    5:  ("bus", 4),
    7:  ("truck", 5),
    9:  ("traffic light", 6),
    11: ("stop sign", 7),
    13: ("bench", 8),
    56: ("chair", 9),
    16: ("dog", 10),
    15: ("cat", 11),
}

COCO_IDS = set(OBSTACLE_CLASSES.keys())
NUM_CLASSES = len(OBSTACLE_CLASSES)


def filter_coco(coco_path: str, output: str, split: str = "train2017"):
    """从 COCO JSON 中过滤障碍物类别标注"""
    ann_file = Path(coco_path) / "annotations" / f"instances_{split}.json"
    img_dir = Path(coco_path) / "images" / split
    out_img_dir = Path(output) / "images" / split
    out_label_dir = Path(output) / "labels" / split

    out_img_dir.mkdir(parents=True, exist_ok=True)
    out_label_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading annotations: {ann_file}")
    with open(ann_file) as f:
        coco = json.load(f)

    # 构建 image_id → image info 映射
    img_map = {img["id"]: img for img in coco["images"]}
    cat_map = {cat["id"]: cat["name"] for cat in coco["categories"]}

    # 筛选障碍物标注
    valid_anns = [a for a in coco["annotations"] if a["category_id"] in COCO_IDS]
    print(f"Filtered {len(valid_anns)} obstacle annotations from {len(coco['annotations'])} total")

    # 按 image_id 分组
    anns_by_image: dict[int, list] = {}
    for ann in valid_anns:
        anns_by_image.setdefault(ann["image_id"], []).append(ann)

    # 生成 YOLO 格式标注文件
    processed = 0
    for img_id, anns in anns_by_image.items():
        img_info = img_map.get(img_id)
        if not img_info:
            continue

        w, h = img_info["width"], img_info["height"]
        yolo_label_path = out_label_dir / f"{Path(img_info['file_name']).stem}.txt"

        lines = []
        for ann in anns:
            bbox = ann["bbox"]  # COCO format: [x, y, w, h]
            x_center = (bbox[0] + bbox[2] / 2) / w
            y_center = (bbox[1] + bbox[3] / 2) / h
            bw = bbox[2] / w
            bh = bbox[3] / h
            cls_id = OBSTACLE_CLASSES[ann["category_id"]][1]
            lines.append(f"{cls_id} {x_center:.6f} {y_center:.6f} {bw:.6f} {bh:.6f}")

        with open(yolo_label_path, "w") as lf:
            lf.write("\n".join(lines))

        # 复制图片（或创建软链接）
        src_img = img_dir / img_info["file_name"]
        dst_img = out_img_dir / img_info["file_name"]
        if src_img.exists():
            shutil.copy2(src_img, dst_img)

        processed += 1

    print(f"Processed {processed} images for {split}")

    # 生成 data.yaml
    yaml_path = Path(output) / "data.yaml"
    names_list = [name for _, (name, _) in sorted(OBSTACLE_CLASSES.items(), key=lambda x: x[1][1])]
    yaml_content = f"""# 障碍物检测数据集 (从 COCO 过滤)
path: {Path(output).absolute().as_posix()}
train: images/train2017
val: images/val2017

nc: {NUM_CLASSES}
names:
"""
    for idx, name in enumerate(names_list):
        yaml_content += f"  {idx}: {name}\n"

    with open(yaml_path, "w") as f:
        f.write(yaml_content)

    print(f"\nDataset ready: {output}")
    print(f"Data YAML: {yaml_path}")


def main():
    parser = argparse.ArgumentParser(description="Filter COCO to obstacle-only dataset")
    parser.add_argument("--coco-path", required=True, help="COCO 2017 root path")
    parser.add_argument("--output", default="./obstacle_dataset", help="Output directory")
    args = parser.parse_args()

    for split in ["train2017", "val2017"]:
        filter_coco(args.coco_path, args.output, split)

    print(f"\n{'='*50}")
    print(f"障碍物数据集生成完成！")
    print(f"类别数: {NUM_CLASSES}")
    print(f"类别: {[n for _, (n, _) in sorted(OBSTACLE_CLASSES.items(), key=lambda x: x[1][1])]}")
    print(f"使用 data.yaml 训练: {args.output}/data.yaml")


if __name__ == "__main__":
    main()
