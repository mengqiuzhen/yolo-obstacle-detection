"""
模型对比脚本: 生成论文需要的对比表格和图表
用法:
  python compare.py                          # 对比所有已训练模型
  python compare.py --weights baseline.pt ghost.pt lite.pt  # 指定权重文件
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from ultralytics import YOLO


def get_model_metrics(model_path: str) -> dict:
    """获取模型的参数量、FLOPs"""
    model = YOLO(model_path)
    # 通过 info() 获取参数量
    m = model.model
    params = sum(p.numel() for p in m.parameters())
    trainable_params = sum(p.numel() for p in m.parameters() if p.requires_grad)

    # FLOPs 估算
    try:
        from ultralytics.utils import get_flops
        flops = get_flops(model.model, 640)
    except Exception:
        flops = 0

    return {
        "params": params,
        "params_M": round(params / 1e6, 2),
        "trainable_params": trainable_params,
        "trainable_params_M": round(trainable_params / 1e6, 2),
        "flops_G": round(flops / 1e9, 2) if flops else None,
    }


def run_validation(model_path: str, data_yaml: str = "coco.yaml") -> dict:
    """在 COCO 验证集上评估"""
    model = YOLO(model_path)
    metrics = model.val(data=data_yaml, split="val", verbose=False)
    return {
        "mAP50": round(float(metrics.box.map50), 4),
        "mAP50_95": round(float(metrics.box.map), 4),
        "precision": round(float(metrics.box.mp), 4),
        "recall": round(float(metrics.box.mr), 4),
    }


def compare_models(model_paths: dict[str, str], data_yaml: str = "coco.yaml"):
    """对比所有模型并生成报告"""
    results = {}

    print("正在评估各模型...")
    for name, path in model_paths.items():
        if not Path(path).exists():
            print(f"  [SKIP] {name}: 权重文件不存在 ({path})")
            continue

        print(f"  Evaluating: {name}")
        arch = get_model_metrics(path)
        detection = run_validation(path, data_yaml)
        results[name] = {**arch, **detection}

    if not results:
        print("没有可评估的模型！")
        return

    # 打印对比表格 (论文格式)
    print("\n" + "=" * 90)
    print("模型对比实验结果")
    print("=" * 90)

    # 表头
    header = f"{'模型':<24} {'Params(M)':>10} {'FLOPs(G)':>10} {'mAP@50':>10} {'mAP@50:95':>10} {'Precision':>10} {'Recall':>10}"
    print(header)
    print("-" * 90)

    baseline = results.get("YOLOv8n (Baseline)", {})

    for name, r in results.items():
        params_str = f"{r['params_M']:.2f}" if r['params_M'] else "N/A"
        flops_str = f"{r['flops_G']:.2f}" if r.get('flops_G') else "N/A"
        line = f"{name:<24} {params_str:>10} {flops_str:>10} {r['mAP50']:>10.4f} {r['mAP50_95']:>10.4f} {r['precision']:>10.4f} {r['recall']:>10.4f}"

        # 相对 baseline 的变化
        if baseline and name != "YOLOv8n (Baseline)":
            param_delta = (r['params_M'] - baseline['params_M']) / baseline['params_M'] * 100
            map_delta = (r['mAP50_95'] - baseline['mAP50_95']) / baseline['mAP50_95'] * 100 if baseline['mAP50_95'] else 0
            line += f"  | Param: {param_delta:+.1f}%, mAP: {map_delta:+.2f}%"

        print(line)

    print("-" * 90)
    print("注: FLOPs 基于 640×640 输入估算")
    print("=" * 90)

    # 生成 LaTeX 表格 (可直接用于论文)
    print("\n\n% === LaTeX 表格 (论文用) ===")
    print(r"\begin{table}[h]")
    print(r"\centering")
    print(r"\caption{不同轻量化策略对比实验}")
    print(r"\label{tab:comparison}")
    print(r"\begin{tabular}{lcccc}")
    print(r"\hline")
    print(r"模型 & 参数量(M) & FLOPs(G) & mAP@50 & mAP@50:95 \\")
    print(r"\hline")

    for name, r in results.items():
        params_str = f"{r['params_M']:.2f}" if r['params_M'] else "-"
        flops_str = f"{r['flops_G']:.2f}" if r.get('flops_G') else "-"
        print(f"{name} & {params_str} & {flops_str} & {r['mAP50']:.3f} & {r['mAP50_95']:.3f} \\\\")

    print(r"\hline")
    print(r"\end{tabular}")
    print(r"\end{table}")

    # 保存 JSON 结果
    output_path = Path(__file__).parent / "comparison_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n详细结果已保存至: {output_path}")

    return results


def main():
    parser = argparse.ArgumentParser(description="对比 YOLO 模型变体")
    parser.add_argument("--weights", nargs="+", help="权重文件路径列表")
    parser.add_argument("--data", default="coco.yaml", help="验证数据集 YAML")
    args = parser.parse_args()

    if args.weights:
        model_paths = {}
        for i, p in enumerate(args.weights):
            model_paths[f"Model-{i+1}"] = p
    else:
        # 默认搜索 runs/ 下的训练结果
        model_paths = {
            "YOLOv8n (Baseline)": "runs/obstacle_detection/baseline/weights/best.pt",
            "YOLOv8n-Ghost": "runs/obstacle_detection/ghost/weights/best.pt",
            "YOLOv8n-Ghost-Lite": "runs/obstacle_detection/ghost_lite/weights/best.pt",
        }

    compare_models(model_paths, args.data)


if __name__ == "__main__":
    main()
