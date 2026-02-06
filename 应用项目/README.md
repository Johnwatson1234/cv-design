# ClassVision AI（智慧课堂分析系统）

一个基于 **PyQt6** 的桌面端可视化应用，使用 **Ultralytics YOLO** 对课堂视频/摄像头画面进行实时检测，并在教师端与学生端两个 Dashboard 中展示：
- 实时检测画面（带框与标签）
- 注意力/行为热力图（Heatmap）
- 行为统计柱状图（Bar Chart）
- 行为趋势折线图（Multi-Line Trend）
- 行为流向图（Sankey-like Flow）
- 检测日志表格（Detection Logs）

## 功能概览

- **双面板（Tab）**：
  - Teacher Dashboard：教师行为/场景类检测与统计
  - Student Dashboard：学生行为类检测与统计
- **视频源切换**：
  - 加载本地视频（mp4/avi/mkv）
  - 打开/关闭摄像头（Camera 0）
- **模型预加载**：
  - 启动登录页时，会通过后台线程预加载 Teacher/Student 两个 YOLO 模型，减少进入主界面后卡顿。
- **主题切换**：
  - 深色 / 浅色主题切换（影响绘图与 QSS 样式）

## 项目结构（核心文件）

- `main.py`：程序入口，启动 `LoginWindow`
- `ui.py`：
  - `LoginWindow`：登录界面（当前为固定账户演示：hebau/hebau）
  - `MainWindow`：主窗口（含双 Dashboard Tab）
  - `DashboardPage`：仪表盘页面（视频显示、热力图、图表、日志）
- `threads.py`：
  - `PreloaderThread`：模型预加载线程
  - `VideoThread`：视频读取 + YOLO 推理 + 统计/热力图生成线程（通过 Qt Signal 发送到 UI）
- `widgets.py`：自绘组件（GlassCard、StatBox、折线图/柱状图/Sankey 图）
- `config.py`：配置项（模型路径、类别映射、主题色与样式表等）

## 环境要求

- Python 3.9+（建议 3.10/3.11）
- 支持运行 Ultralytics YOLO 的环境（CPU 可跑，GPU 可加速）

## 安装依赖

建议使用虚拟环境：

# 创建 conda 虚拟环境（示例：Python 3.9）
conda create -n yolo python=3.9 -y

# 激活环境
conda activate yolo/bin/activate

安装依赖：

```bash
pip install -r requirements.txt
```

> 说明：`ultralytics` 依赖 `torch`。不同平台/显卡的 torch 安装方式可能不同；如遇到安装慢或 CUDA 版本问题，请参考 PyTorch 官方安装指引：https://pytorch.org/get-started/locally/

## 运行

```bash
python main.py
```

登录信息（当前写死用于演示）：
- 用户名：`hebau`
- 密码：`hebau`

## 模型与资源准备

### 1) YOLO 模型文件
在 `config.py` 中配置了模型文件名：

- 教师端模型：`TEACHER_MODEL_PATH = "best_8_2.pt"`
- 学生端模型：`STUDENT_MODEL_PATH = "best_3.pt"`

请将对应 `.pt` 文件放在项目根目录，或者将路径改为你的实际位置（支持相对/绝对路径）。

> 若模型加载失败，代码会回退尝试加载 `yolov8n.pt`（ultralytics 默认模型）。但你的类别映射与统计逻辑可能与默认模型不匹配。

### 2) 默认视频
`config.py` 默认视频源：

- `DEFAULT_VIDEO_SOURCE = "student.mp4"`

请确保项目根目录存在 `student.mp4`，或者修改该配置为你自己的视频文件路径。

### 3) 登录页 Logo（可选）
`ui.py` 登录页会加载 `hebau.jpg`：
- 若存在则显示图片
- 若不存在则显示文本 “HEBAU”

## 类别映射说明（重要）

检测结果类别名来自 YOLO 模型的 `results.names[cls_id]`，在 `threads.py` 中会做一次 **key substring 匹配**：

- 教师端映射：`config.TEACHER_MAP`
- 学生端映射：`config.STUDENT_MAP`

匹配逻辑（简化描述）：
- 将 YOLO 输出类别名转为小写 `name_lower`
- 遍历 `action_map`，如果 `key in name_lower` 则认为匹配成功
- 匹配成功会用于：
  - 统计计数（stats）
  - 框颜色（color）
  - UI 行为标签显示（action_label）

因此，**你的模型类别名中应包含这些 key**（例如 teacher 侧 key 包含 `guide`, `answer`, `on-stage interaction`, `blackboard-writing` 等）。

如不匹配，你会看到：
- 统计值为 0
- 日志 action 显示为原始类别名

## 常见问题（Troubleshooting）

### 1) 打开摄像头失败
- Windows 上摄像头 index 可能不是 0，可改为 1/2
- 确保没有被其他软件占用

### 2) 推理很慢 / UI 卡顿
- CPU 推理可能较慢，建议使用 GPU + CUDA torch
- 降低输入分辨率（目前热力图使用 320×180，小图已做加速；主画面仍取原帧绘制）
- 使用更小模型（例如 yolov8n / 自训 nano 模型）

### 3) 类别统计不对
- 检查模型的类别名是否包含 `TEACHER_MAP` / `STUDENT_MAP` 里的 key
- 必要时修改 key 为你的实际类别名（建议用全小写并确保能被 substring 命中）

## 可配置项

在 `config.py` 中常改项：
- `DEFAULT_VIDEO_SOURCE`
- `TEACHER_MODEL_PATH` / `STUDENT_MODEL_PATH`
- `TEACHER_MAP` / `STUDENT_MAP`
- `IS_DARK_MODE`、`THEME_COLORS`、`DARK_STYLESHEET`、`LIGHT_STYLESHEET`

## License

如需开源/发布，请补充你的 License（MIT/Apache-2.0/GPL 等）。