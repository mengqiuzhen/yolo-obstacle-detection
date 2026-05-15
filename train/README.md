# 模型训练与对比实验

## 模型变体

| 模型 | 参数量 | vs Baseline | 说明 |
|------|--------|-------------|------|
| YOLOv8n (Baseline) | 3.16M | — | 标准 Conv + C2f 骨干 |
| YOLOv8n-Ghost | 1.87M | ↓40.9% | Ghost Module 轻量化 |
| YOLOv8n-Ghost-Lite | 0.82M | ↓74.2% | Ghost + 缩减通道，极致轻量 |

## 训练方式

### 方式1: AutoDL（推荐）

AutoDL 是国内 GPU 云平台，RTX 3080/3090 约 1-2 元/小时。

**步骤：**

1. 打开 [AutoDL](https://www.autodl.com/)，租用一台 GPU 实例
   - 镜像选 `PyTorch 2.x + CUDA 12.x`
   - GPU 推荐 RTX 3090（24G 显存，训练快）
2. 通过 Jupyter Lab 或 SSH 连接容器
3. 上传 `train/` 目录到容器（直接拖拽到 Jupyter 文件管理）
4. 在终端中运行：

```bash
# 先确保 ultralytics 已安装
pip install ultralytics -q

# 训练全部三个变体（约 8-12 小时）
python train_autodl.py

# 或只训练其中一个快速验证
python train_autodl.py --model ghost_lite --epochs 50
```

5. 训练完成后打包下载权重：

```bash
# 打包
tar -czf /root/autodl-tmp/weights.tar.gz -C /root/autodl-tmp/yolo_training .

# 在 AutoDL 文件管理页面右键下载 weights.tar.gz
```

6. 解压到本地 `weights/` 目录，修改 `.env`：

```env
YOLO_MODEL_PATH=weights/ghost_lite/weights/best.pt
```

**COCO 数据集**：AutoDL 部分镜像预装了 COCO，如果没有，ultralytics 会自动下载到 `~/datasets/coco`（约 20GB，首次需等待）。

### 方式2: Google Colab（免费GPU）

参考 `train_colab.py`，按 cell 依次执行。

### 方式3: 本地训练（需要 GPU）

```bash
python train/train.py --model all --epochs 100
```

CPU 快速测试：
```bash
python train/train.py --model ghost_lite --epochs 1 --batch 2 --device cpu
```

## 模型对比

训练完成后运行：

```bash
python train/compare.py
```

输出：
- 终端对比表格
- LaTeX 论文表格（可直接粘贴到论文）
- `comparison_results.json`

## 障碍物数据集（可选）

如需聚焦障碍物类别而非全部 80 类 COCO：

```bash
# 在 AutoDL/Colab 上，从 COCO 筛选 12 类障碍物
python dataset_prepare.py --coco-path /root/autodl-tmp/coco --output ./obstacle_dataset
```

然后修改训练时的 data 参数为 `./obstacle_dataset/data.yaml`。
