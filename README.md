# 动平台障碍物识别系统（轻量化卷积神经网络）

基于 **FastAPI + YOLOv8 + Ghost Module 轻量化改进** 的本科毕业设计项目。
包含完整的训练对比实验（baseline / Ghost / Ghost-Lite）和现代化前端界面。

## 核心能力

- 用户注册/登录（JWT 双Token：Access + Refresh）
- RBAC 权限控制（admin / user）
- 真实 YOLO 推理（支持模型切换：baseline / ghost / ghost_lite）
- 检测记录持久化（MySQL）
- 统一响应封装 + 全局异常处理
- 现代暗色主题 SPA 前端（Canvas 检测框可视化 + 拖拽上传 + Token 自动刷新）
- 管理员后台（用户管理 + 全局记录筛选）
- 三组模型对比实验（Baseline / Ghost / Ghost-Lite）

## 项目结构

```text
project/
├── app/
│   ├── main.py
│   ├── api/
│   │   ├── deps.py
│   │   └── routes/
│   │       ├── auth.py        # 认证（注册/登录/刷新/当前用户）
│   │       ├── users.py       # 用户管理（admin）
│   │       └── detection.py   # 检测（上传/推理/记录）
│   ├── core/
│   │   ├── config.py          # 环境变量配置
│   │   ├── security.py        # JWT + 密码哈希
│   │   ├── response.py        # 统一响应格式
│   │   └── exceptions.py      # 全局异常处理
│   ├── db/
│   │   ├── base.py            # SQLAlchemy Base
│   │   └── session.py         # 数据库会话
│   ├── models/
│   │   ├── user.py            # 用户模型
│   │   └── detection_record.py # 检测记录模型
│   ├── schemas/
│   │   ├── auth.py            # 认证请求/响应
│   │   ├── user.py            # 用户输出
│   │   └── detection.py       # 检测输出
│   └── services/
│       ├── auth_service.py    # 认证逻辑
│       ├── user_service.py    # 用户管理
│       └── detection_service.py # YOLO推理 + 记录管理
├── frontend/
│   └── dist/
│       └── index.html         # 现代 SPA 前端（单文件，无构建工具依赖）
├── train/
│   ├── train.py               # 训练脚本（支持 Colab / 本地）
│   ├── train_colab.py         # Colab 训练参考代码
│   ├── compare.py             # 模型对比 + LaTeX 论文表格
│   ├── dataset_prepare.py     # COCO障碍物类别过滤
│   ├── models/
│   │   └── yolov8_ghost_lite.yaml # 自定义超轻量模型（0.82M）
│   └── README.md              # 训练说明
├── sql/
│   └── init_mysql.sql
├── weights/
│   └── yolov8n.pt
├── .env.example
├── requirements.txt
└── README.md
```

## 模型变体

| 模型 | 参数量 | 对比基线 | 说明 |
|------|--------|----------|------|
| YOLOv8n (Baseline) | 3.16M | — | 标准 Conv + C2f |
| YOLOv8n-Ghost | 1.87M | ↓40.9% | Ghost Module 轻量化 |
| YOLOv8n-Ghost-Lite | 0.82M | ↓74.2% | Ghost + 缩减通道 |

## 快速启动

### 1) 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate    # Linux/Mac
# .\.venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
```

### 2) 初始化服务

1. 启动 MySQL，执行 `sql/init_mysql.sql`
2. 下载 YOLO 权重（模型文件未包含在仓库中，需自行下载）：
   ```bash
   mkdir weights
   # 官方 YOLOv8n 预训练权重（约 6.5MB）
   wget https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt -O weights/yolov8n.pt
   # 或使用自己训练的权重放入对应子目录
   ```

### 3) 环境变量

复制 `.env.example` 为 `.env`：

- `DATABASE_URL` — MySQL 连接字符串
- `YOLO_MODEL_PATH` — 模型权重路径
- `YOLO_MODEL_VARIANT` — 模型变体：baseline / ghost / ghost_lite
- `JWT_SECRET_KEY` — JWT 密钥

### 4) 启动

```bash
uvicorn app.main:app --reload
```

Swagger: http://127.0.0.1:8000/docs

### 5) 训练模型

见 `train/README.md`。

## 默认测试账号

自行注册，用户名 `admin` 自动授予管理员角色。

## 前端说明

单文件现代 SPA（`frontend/dist/index.html`），暗色主题：

- 登录/注册（表单切换）
- 拖拽上传 + 图片预览
- Canvas 实时绘制检测框（类别标签 + 置信度）
- 检测历史（含缩略图）
- Token 自动静默刷新
- 管理员后台（用户管理 / 全局记录）

## 核心接口

- `POST /api/auth/register` — 注册
- `POST /api/auth/login` — 登录
- `POST /api/auth/refresh` — 刷新 Token
- `GET /api/auth/me` — 当前用户
- `GET /api/users` — 用户列表（admin）
- `DELETE /api/users/{id}` — 删除用户（admin）
- `POST /api/detections/upload` — 上传检测
- `GET /api/detections/records` — 检测记录
- `GET /api/detections/records/admin` — 全局记录（admin）
