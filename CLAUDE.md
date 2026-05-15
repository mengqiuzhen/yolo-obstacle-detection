# YOLO 毕设项目 — 开发日志

## 项目概览

YOLOv8 轻量化目标检测毕设。两条实验线：
- **COCO 80 类全量**：Baseline vs Ghost vs Ghost-Lite 三模型对比
- **障碍物 12 类**（COCO 子集）：Ghost-Lite vs Ghost-Lite+ECA 消融实验

训练平台：AutoDL (RTX 4090D, PyTorch 2.3.0+cu121, ultralytics 8.4.45)

## 模型架构速查

| 模型 | 配置文件 | 参数量 | GFLOPs | 关键差异 |
|------|---------|--------|--------|---------|
| Baseline | yolo8n.yaml (官方) | 3.16M | 8.9 | 标准Conv + C2f |
| Ghost | yolo8-ghost.yaml (官方) | 1.87M | 5.8 | GhostConv替换Conv, C3Ghost替换C2f |
| Ghost-Lite | train/models/yolov8_ghost_lite.yaml (自定义) | 1.06M | 4.0 | Ghost基础上再缩通道([0.25,0.20] vs [0.33,0.25]) |
| 障碍物 Ghost-Lite | 同上 + nc=12 | 1.06M | ~3.7 | 同上，数据集过滤为12类障碍物 |
| 障碍物 Ghost-Lite+ECA | 同上 + ECA注意力 | 1.06M | ~3.7 | Ghost-Lite neck中插入ECA模块 |

## Ghost 技术原理

- 来源：华为 GhostNet (CVPR 2020, arxiv 1911.11907)
- 核心：标准卷积生成的特征图存在冗余 → GhostConv 先生成一半"内在特征"(标准Conv)，再用廉价depthwise conv生成"幽灵特征"，concat还原通道数
- 实现位置：ultralytics/nn/modules/conv.py:330 (GhostConv), block.py:421 (C3Ghost), block.py:441 (GhostBottleneck)

## 训练状态 (2026-05-06)

> 注意：Ghost 和 Ghost-Lite 的"有效Epochs" = 旧30ep(权重初始化) + 新训练轮数。"resume"在本项目中 = 加载权重初始化 + 新训练（非true resume），故CSV只记录当前run的轮数。

### COCO 80类
| 模型 | CSV Epochs | 有效Epochs | mAP50 | mAP50-95 | 状态 |
|------|-----------|-----------|-------|----------|------|
| Baseline | 100 | 100 | 0.513 | 0.362 | ✅ 完成 |
| Ghost | 70 | 30+70=100 | 0.400 | 0.267 | ✅ 完成（验证OOM被kill，需补验证） |
| Ghost-Lite | 63 | 30+63=93 | 0.333 | 0.215 | ⚠️ 差7ep（被截断，但已够用） |

### 障碍物 12类
| 模型 | CSV Epochs | 有效Epochs | mAP50 | mAP50-95 | 状态 |
|------|-----------|-----------|-------|----------|------|
| Ghost-Lite | 50 | 50 | 0.402 | 0.261 | ✅ 完成 |
| Ghost-Lite+ECA | 50 | 50 | 0.377 | 0.242 | ✅ 完成（AdamW重训） |

### 旧版结果（MuSGD/auto optimizer，已弃用）
| 模型 | Epochs | mAP50 | mAP50-95 | 备注 |
|------|--------|-------|----------|------|
| Ghost (COCO) | 30 | 0.278 | 0.245 | 保存在 weights/旧的/ |
| Ghost-Lite (COCO) | 30 | 0.292 | 0.187 | 保存在 weights/旧的/ |
| Ghost-Lite (障碍物) | 50 | 0.377 | 0.242 | 保存在 weights/旧的/ |
| Ghost-Lite+ECA (障碍物) | 50 | 0.370 | 0.236 | 保存在 weights/旧的/ |

## 关键发现

1. **autoDL.txt 中"训练失败"是误报**：脚本检查权重路径与保存路径不一致。三个模型都训练成功。

2. **Ghost @100ep 有效轮数**：mAP50=0.400, mAP50-95=0.267。用 Baseline 59% 参数、65% 计算量拿到 74% 精度。30ep (mAP50-95=0.245) → 100ep 提升 2.2 点。

3. **Ghost-Lite @93ep 有效轮数**：mAP50=0.333, mAP50-95=0.215。用 Baseline 34% 参数、45% 计算量拿到 59% 精度。训练在 epoch 63/70 时被截断（实例关闭），差7ep但趋势已平，可用。

4. **障碍物 Ghost-Lite 重新训练后精度跃升**：从 mAP50=0.377→0.402 (+2.5点)，原因是切换优化器（MuSGD→AdamW + cos_lr）。底层逻辑：12类障碍物数据集较小(~40K图片)，AdamW的自适应学习率比MuSGD更适合小数据场景。

5. **ECA AdamW重训完成**：新版 Ghost-Lite+ECA (AdamW) mAP50=0.377, mAP50-95=0.242。相比旧版 (MuSGD) mAP50=0.370 提升 0.7 点，但相比纯Ghost-Lite (AdamW, mAP50=0.402) 仍低约 2.5 点。说明在12类障碍物数据集上，ECA注意力模块的增益未超过优化器切换带来的提升，且可能因模型容量限制（通道数极低）导致注意力权重学习不充分。

## 项目目录结构

```
e:\Projects\YOLO\
├── weights/                    # 训练权重和结果
│   ├── baseline/               # YOLOv8n COCO (100ep)
│   ├── ghost/                  # YOLOv8n-Ghost COCO (100ep)
│   ├── ghost-lite/             # YOLOv8n-Ghost-Lite COCO (30ep, 待补训)
│   ├── 障碍物 Ghost-Lite/      # 障碍物12类 (50ep)
│   ├── 障碍物 Ghost-Lite+ECA/  # 障碍物12类+ECA (50ep)
│   └── yolov8n.pt              # 官方预训练权重
├── train/                      # 训练脚本和配置
│   ├── train_autodl.py         # AutoDL训练主脚本
│   ├── train_obstacle.py       # 障碍物数据集训练脚本
│   ├── models/yolov8_ghost_lite.yaml  # 自定义Ghost-Lite配置
│   ├── eca_module.py           # ECA注意力模块实现
│   ├── compare.py              # 模型对比脚本
│   └── generate_figures.py     # 论文图表生成
├── autoDL.txt                  # AutoDL训练日志（含Ghost+Ghost-Lite 30ep输出）
└── app/                        # FastAPI推理服务
    └── weights/旧的/            # 旧版训练结果（MuSGD，已弃用）
```

## 待办

- [x] Ghost 补训到 100ep 有效轮数（✅ mAP50=0.400, mAP50-95=0.267）
- [x] Ghost-Lite 补训（实际完成 30+63=93ep，被截断但够用，mAP50=0.333, mAP50-95=0.215）
- [ ] Ghost 单独跑验证（百ep训练后验证阶段 OOM kill）
- [ ] Ghost-Lite 单独跑验证（63ep后验证阶段也可能被kill）
- [x] Ghost-Lite+ECA 障碍物：AdamW重训完成，mAP50=0.377, mAP50-95=0.242
- [ ] 运行 `train/compare.py` 生成三模型对比表格和 LaTeX
- [ ] 运行 `train/generate_figures.py` 生成论文用收敛曲线图
- [ ] 论文中注明：训练参数已统一为 AdamW+cos_lr（新旧结果对比见"旧版结果"表）
