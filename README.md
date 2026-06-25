# 膀胱超声图像分割与容积计算

> 基于膀胱超声图像的分割（U-Lite / Snake）与容积自动计算项目
>
> 数据来源：[Roboflow Universe - Bladder Dataset](https://universe.roboflow.com/daniel-ygqvp/bladder-of3i9)（CC BY 4.0）
>
> 超声图像来自 Apache C62 超声设备的膀胱扫描视频，以及其他超声源（Bladder_Trans/Sag 等）

---

## 目录结构

```
calculation/
├── dataset/                                     # Roboflow 原始完整数据集
├── dataset1/                                    # 处理后的 dataset1（COCO → YOLO 转换，train/valid/test 划分）
├── dataset2/                                    # 空目录（占位）
├── dataset3/                                    # 处理后的 dataset3（COCO 格式，测试 Snake 使用）
├── test_1/                                      # Snake 算法实验脚本目录
├── ulite_snake_results/                         # U-Lite + Snake 流水线输出结果
├── single_pair_calc.py                          # 膀胱容积计算脚本
├── prepare_dataset1_ulite.py                    # dataset1 U-Lite 训练数据准备
├── prepare_ulite_training.py                    # 通用的 U-Lite 训练数据准备
├── fix_dataset1_labels.py                       # dataset1 标签修正
├── visualize_dataset3_coco.py                   # dataset3 COCO 标注可视化
└── README.md                                    # 本文档
```

---

## 数据集

### 数据来源

所有数据集均源自 [Roboflow Universe 上的 Bladder 项目](https://universe.roboflow.com/daniel-ygqvp/bladder-of3i9)，许可证为 CC BY 4.0。

**训练集来源组成：**

| 来源 | 说明 |
|---|---|
| `Apache_C62_Bladder_mp4-*.jpg` | Apache C62 超声设备录制的膀胱扫描视频帧 |
| `Bladder_Trans_Female_Video_mp4-*.jpg` | 女性经阴道超声膀胱视频帧 |
| `Bladder_Trans_Male_mp4-*.jpg` | 男性经直肠超声膀胱视频帧 |
| `Bladder_Sag_Female_png.jpg` | 女性膀胱矢状面超声图像 |
| `Bladder_Sag_Male_png.jpg` | 男性膀胱矢状面超声图像 |
| `Bladder_Trans_Female_2_png.jpg` | 女性经阴道超声膀胱图像 |
| `Bladder_Trans_Female_png.jpg` | 女性经阴道超声膀胱图像 |
| `Bladder_gain30/70_png.jpg` | 不同增益设置的膀胱超声图像 |
| `Img_20210720_18*.jpg` | 其他膀胱超声图像 |

### 数据集划分

| 数据集 | 图像尺寸 | 标注格式 | 用途 |
|---|---|---|---|
| `dataset/` | ~552×480 | Roboflow 原始导出（原始分类 `_classes.csv`） | 完整原始数据集，含 3 倍数据增强副本 |
| `dataset1/` | ~552×480 | COCO 原始 + YOLO 格式（`labels/`） | 转换为 YOLO 标注格式，**用于 U-Lite 训练** |
| `dataset2/` | — | — | 空目录（预留占位） |
| `dataset3/` | ~552×480 | COCO JSON（`_annotations.coco.json`） | 保留 COCO 格式，**用于 Snake 算法测试** |

### 数据格式

#### dataset/

- `train/` — 训练集图像，每张原始图像对应 3 个增强副本（Roboflow 自动增强）
- `valid/` — 验证集图像 + `_classes.csv`（分类标签）
- `test/` — 测试集图像 + `_classes.csv`
- `search_*.py` — 文献搜索脚本（用于搜索膀胱超声相关论文）

#### dataset1/

```
dataset1/
├── train/ ├── images/  # 训练图像（.jpg）
│          └── labels/  # YOLO 格式标注（.txt）
├── valid/ ├── images/  # 验证图像
│          └── labels/  # YOLO 格式标注
├── test/  ├── images/  # 测试图像
│          └── labels/  # YOLO 格式标注
└── data.yaml           # 数据集配置（路径、类别数、类别名）
```

#### dataset3/

```
dataset3/
├── train/ images + _annotations.coco.json     # 训练集 + COCO 标注
├── valid/ images + _annotations.coco.json     # 验证集 + COCO 标注
├── test/  images + _annotations.coco.json     # 测试集 + COCO 标注
└── vis_results_coco/                           # COCO 标注可视化结果（可选输出）
```

---

## Python 脚本说明

### 数据预处理脚本

#### `prepare_dataset1_ulite.py`
- 将 dataset1 的 Roboflow 原始格式转换为 YOLO 文本标注格式
- 为 U-Lite 训练准备规范的目录结构（`images/` + `labels/`）
- 生成 `train.txt` / `valid.txt` / `test.txt` 划分文件
- 输出到 `data/dataset1_ulite/` 目录（供 [u-lite](../u-lite/) 项目使用）

#### `prepare_ulite_training.py`
- 通用的 U-Lite 训练数据准备脚本
- 支持从数据集自动创建 U-Lite 所需的输入结构
- 将多边形标注转换为 U-Lite 可读的掩膜格式

#### `fix_dataset1_labels.py`
- 修正 dataset1 中的标签格式或标注错误
- 确保标签文件符合 YOLO 格式规范

#### `visualize_dataset3_coco.py`
- 可视化 dataset3 中 COCO 格式的标注
- 在图像上绘制分割多边形（青色半透明填充 + 青色轮廓）
- 输出带标注的图像 + `index.html` 画廊页面
- 用于人工检查标注质量

---

### 分割与容积计算

#### `single_pair_calc.py` — 膀胱容积自动计算

核心业务脚本。对正交双平面超声图像计算膀胱容积。

**实现方法：**

1. **扇形掩膜提取** — 二值化 + 形态学处理提取超声有效扫描区域
2. **暗区检测** — 尿液呈暗区（无回声），通过阈值 `BINARY_INV` 检测
3. **形态学断头台** — 闭运算填补破洞 + 大核开运算斩断声影尾巴
4. **Watershed 分割** — 解决多暗区粘连，选择最靠近中心的候选区
5. **容积计算** — 正交平面法：`V = 0.52 × W × D × H`

**输出示例：**
```
Metrics:
  Width (W): 5.23 cm
  Depth (D): 4.87 cm
  Height (H): 6.12 cm
Final Volume: 81.15 mL
```

---

### Snake 算法实验（`test_1/`）

| 文件 | 说明 |
|---|---|
| `test.py` | **Snake 流水线实验脚本** — 提取超声扇形锥体 + 用 Active Contour 提取膀胱轮廓。可视化输出：原图+红色初始轮廓 → 锥体区域（灰度）→ Snake 绿色最终轮廓 |
| `snake_pipeline.py` | **Snake 基线分割器** — 封装为 `BladderSnakeSegmenter` 类，流水线：扇形掩膜 → 形态学断头台清洗 → 等距重采样 → Snake 主动轮廓微调。输出为蓝色轮廓结果图 |
| `*_result.jpg` | test_1 中 Snake 流水线的运行示例输出 |

#### `test_1/test.py` 处理流程

```
输入图像 → 二值化(阈值15) → 腐蚀(5×5) → 膨胀(5×5)
    → 最大连通域（超声扇形）→ 扇形掩膜
    → 中值滤波(11×11) → 反向二值化检测暗区(阈值45)
    → 开运算去噪(15×15) → 最大暗区（膀胱初始估计）
    → Snake(Gaussian sigma=3, alpha=0.015, beta=10, gamma=0.001, max_iter=2500)
    → 可视化：红色虚线=初始轮廓 / 绿色实线=Snake结果
```

#### `test_1/snake_pipeline.py` 处理流程

```
输入图像 → 扇形掩膜(腐蚀15px避开探头光晕)
    → 中值滤波 → 反向二值化(阈值55)
    → 闭运算(15×15) → 开运算(25×25) ← 大核斩断声影
    → 等距重采样(400点) → Snake(alpha=0.015, beta=0.5, gamma=0.01, w_edge=3.0)
    → 结果输出：蓝色轮廓
```

---

## U-Lite + Snake 流水线结果（`ulite_snake_results/`）

来自 [u-lite/ulite_snake_pipeline.py](../u-lite/ulite_snake_pipeline.py) 的输出：

| 文件 | 说明 |
|---|---|
| `*_snake.jpg` | U-Lite 粗分割 + Snake 精修结果图 |

- **黄色** = Snake 精修轮廓
- **蓝色** = U-Lite 原始轮廓
- 输入源：dataset1 测试集

当前包含 10 张结果图像（对应 dataset1 test 的 10 张测试图）。

---

## 数据流总结

```
Roboflow Bladder Dataset
    │  (原始导出，3增强副本/图)
    ▼
dataset/  (原始完整数据集)
    │
    ├──► dataset1/ (COCO原始 + YOLO格式标签)
    │       │
    │       ├──► u-lite/train.py ← 训练 U-Lite 模型
    │       │
    │       └──► u-lite/ulite_snake_pipeline.py ← U-Lite + Snake
    │               │
    │               └──► ulite_snake_results/  (输出)
    │
    ├──► dataset2/ (空 / 预留)
    │
    └──► dataset3/ (保留COCO格式)
            │
            ├──► visualize_dataset3_coco.py  (标注可视化)
            │
            └──► test_1/test.py & snake_pipeline.py  (Snake实验)
                    │
                    └──► snake_results/  (输出)
```

---

## 颜色约定

| 颜色 | 脚本 | 含义 |
|---|---|---|
| 青色 | `visualize_dataset3_coco.py` | COCO 标注分割多边形 + 轮廓 |
| 绿色 | `test_1/test.py` | Snake 算法最终轮廓 |
| 蓝色 | `test_1/snake_pipeline.py` | Snake 基线最终轮廓 |
| 黄色 | `ulite_snake_results/` | Snake 精修轮廓（来自 u-lite 项目） |
| 红色虚线 | `test_1/test.py` | Snake 初始轮廓 |
| 蓝色 | `ulite_snake_results/` | U-Lite 原始轮廓（来自 u-lite 项目） |
