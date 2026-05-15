"""
ECA (Efficient Channel Attention) 模块 — 论文核心创新点

Wang et al. "ECA-Net: Efficient Channel Attention for Deep CNN", CVPR 2020
https://arxiv.org/abs/1910.03151

原理:
  输入特征图 H×W×C → 全局平均池化 → 1×1×C
  → 1D卷积(自适应kernel size)建模局部通道关系 → Sigmoid
  → 与原特征图逐通道相乘 → 增强关键通道，抑制无关通道

优势: 几乎不增加参数(<100)，即插即用
"""

import torch
import torch.nn as nn
import math


class ECA(nn.Module):
    """高效通道注意力模块"""

    def __init__(self, channels: int, k_size: int | None = None):
        super().__init__()
        # 自适应 kernel size: k = |log2(C)/2 + 1/2|_odd
        if k_size is None:
            k_size = int(abs(math.log2(channels) / 2 + 0.5))
            k_size = k_size if k_size % 2 == 1 else k_size + 1  # 确保是奇数

        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.conv = nn.Conv1d(1, 1, kernel_size=k_size, padding=k_size // 2, bias=False)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # x: [B, C, H, W]
        y = self.avg_pool(x)           # [B, C, 1, 1]
        y = y.squeeze(-1).transpose(-1, -2)  # [B, 1, C]
        y = self.conv(y)               # [B, 1, C]  1D卷积捕获局部通道关系
        y = y.transpose(-1, -2).unsqueeze(-1)  # [B, C, 1, 1]
        y = self.sigmoid(y)
        return x * y.expand_as(x)      # 逐通道加权


def insert_eca_to_neck(model, insert_layers: list[int] | None = None):
    """
    在 YOLO neck 的指定 C3Ghost 层后插入 ECA 注意力模块。
    默认在 P3 和 P4 特征层后插入（对小/中尺度障碍物敏感）。

    用法:
        from ultralytics import YOLO
        model = YOLO('yolov8_ghost_lite.yaml')
        insert_eca_to_neck(model.model, insert_layers=[12, 15])
        # 然后正常训练
    """
    if insert_layers is None:
        insert_layers = [12, 15]  # neck 的 P4 和 P3 输出层（高分辨率特征）

    model_list = model.model
    eca_count = 0

    for idx in insert_layers:
        if idx >= len(model_list):
            continue
        original = model_list[idx]
        out_channels = _get_out_channels(original)
        if out_channels is None:
            out_channels = _infer_channels(model_list, idx)

        eca = ECA(out_channels)
        model_list[idx] = nn.Sequential(original, eca)
        eca_count += 1

    print(f"ECA 已插入 {eca_count} 个 neck 层 (layers={insert_layers})")
    return model


def _get_out_channels(module) -> int | None:
    """尝试获取模块的输出通道数"""
    if hasattr(module, 'out_channels'):
        return module.out_channels
    if hasattr(module, 'cv3') and hasattr(module.cv3, 'out_channels'):
        return module.cv3.out_channels
    if hasattr(module, 'cv2') and hasattr(module.cv2, 'out_channels'):
        return module.cv2.out_channels
    return None


def _infer_channels(model_list, idx: int) -> int:
    """尝试从前一层推断通道数"""
    for i in range(idx - 1, -1, -1):
        ch = _get_out_channels(model_list[i])
        if ch:
            return ch
    return 256  # fallback


def build_eca_model(yaml_path: str):
    """
    构建带 ECA 注意力的改进模型。

    用法:
        model = build_eca_model('models/yolov8_ghost_lite.yaml')
        model.train(data='obstacle.yaml', epochs=50, ...)
    """
    from ultralytics import YOLO

    model = YOLO(yaml_path)
    insert_eca_to_neck(model.model)
    return model
