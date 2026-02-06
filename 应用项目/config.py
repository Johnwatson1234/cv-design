from PyQt6.QtGui import QColor

# 默认视频源
DEFAULT_VIDEO_SOURCE = "student.mp4"

# 当前主题状态 (默认为深色)
IS_DARK_MODE = True

# 预加载模型缓存
PRELOADED_MODELS = {}

# 颜色配置字典 (用于 paintEvent 绘图)
THEME_COLORS = {
    'dark': {
        'text_primary': '#cbd5e1',
        'text_secondary': '#94a3b8',
        'chart_grid': 'rgba(255, 255, 255, 0.1)',
        'axis_line': '#64748b',
        'corner_color': '#0ea5e9',
        'sankey_total_bg_1': '#0e55e9',
        'sankey_total_bg_2': '#38bdf8',
        'sankey_text': '#ffffff',
    },
    'light': {
        'text_primary': '#334155',
        'text_secondary': '#64748b',
        'chart_grid': 'rgba(0, 0, 0, 0.1)',
        'axis_line': '#94a3b8',
        'corner_color': '#0284c7',
        'sankey_total_bg_1': '#3b82f6',
        'sankey_total_bg_2': '#60a5fa',
        'sankey_text': '#ffffff',
    }
}

def get_theme_color(key: str) -> QColor:
    mode = 'dark' if IS_DARK_MODE else 'light'
    return QColor(THEME_COLORS[mode][key])

def get_theme_hex(key: str) -> str:
    mode = 'dark' if IS_DARK_MODE else 'light'
    return THEME_COLORS[mode][key]

# --- 教师端配置 ---
TEACHER_MODEL_PATH = "teacher.pt"
TEACHER_MAP = {
    "guide": "Guiding",
    "answer": "Answering",
    "on-stage interaction": "Interaction",
    "blackboard-writing": "Writing",
    "teacher": "Teacher",
    "stand": "Standing",
    "screen": "Screen",
    "blackboard": "Blackboard"
}

# --- 学生端配置 ---
STUDENT_MODEL_PATH = "student.pt"
STUDENT_MAP = {
    "hand-raising": "Hand Raising",
    "reading": "Reading",
    "writing": "Writing"
}

# ---------------- 样式表 (Stylesheets) ----------------

DARK_STYLESHEET = """
QMainWindow, QWidget#LoginWindow {
    background-color: #050b14;
    background-image: radial-gradient(circle at 50% 50%, #0f172a 0%, #050b14 100%);
}
QWidget { font-family: 'Segoe UI', sans-serif; color: #cbd5e1; }
QLabel { color: #cbd5e1; }
QTabWidget::pane { border: 1px solid rgba(56, 189, 248, 0.2); background: #0f1115; border-radius: 8px; }
QTabBar::tab { background: rgba(15, 23, 42, 0.8); color: #94a3b8; border: 1px solid rgba(56, 189, 248, 0.1); border-bottom-color: #0f1115; border-top-left-radius: 4px; border-top-right-radius: 4px; padding: 8px 20px; margin-right: 2px; font-weight: bold; }
QTabBar::tab:selected { background: rgba(14, 165, 233, 0.2); color: #38bdf8; border-color: rgba(56, 189, 248, 0.5); }
QTabBar::tab:hover { background: rgba(56, 189, 248, 0.1); }
QPushButton { background-color: rgba(56, 189, 248, 0.1); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); padding: 6px 12px; border-radius: 4px; font-weight: bold; }
QPushButton:hover { background-color: rgba(56, 189, 248, 0.2); border: 1px solid #38bdf8; color: white; }
QLineEdit { background-color: rgba(10, 15, 30, 0.8); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 4px; color: #cbd5e1; padding: 10px 12px; }
QLineEdit:focus { border: 1px solid #38bdf8; background-color: rgba(14, 165, 233, 0.1); }
QFrame.GlassCard { background-color: rgba(10, 15, 30, 0.7); border: 1px solid rgba(56, 189, 248, 0.15); border-radius: 12px; }
QFrame.GlassCard:hover { border: 1px solid rgba(56, 189, 248, 0.4); }
QTableWidget { background-color: transparent; gridline-color: rgba(56, 189, 248, 0.1); border: none; font-family: 'Consolas'; font-size: 11px; }
QTableWidget::item { border-bottom: 1px solid rgba(255, 255, 255, 0.05); }
QTableWidget::item:selected { background-color: rgba(14, 165, 233, 0.2); }
QHeaderView::section { background-color: rgba(15, 23, 42, 0.8); color: #0ea5e9; border: none; font-weight: bold; border-bottom: 1px solid rgba(56, 189, 248, 0.3); }
QScrollBar:vertical { background: rgba(0,0,0,0.2); width: 6px; }
QScrollBar::handle:vertical { background: rgba(56, 189, 248, 0.3); min-height: 20px; border-radius: 3px; }
QPushButton#ThemeBtn { background-color: transparent; border: none; color: #fbbf24; font-size: 16px; }
QPushButton#ThemeBtn:hover { background-color: rgba(255, 255, 255, 0.1); border-radius: 15px; }
"""

LIGHT_STYLESHEET = """
QMainWindow, QWidget#LoginWindow {
    background-color: #e2e8f0;
}
QWidget { font-family: 'Segoe UI', sans-serif; color: #334155; }
QLabel { color: #334155; }
QTabWidget::pane { border: 1px solid #cbd5e1; background: #f8fafc; border-radius: 8px; }
QTabBar::tab { background: #e2e8f0; color: #64748b; border: 1px solid #cbd5e1; border-bottom-color: #f8fafc; border-top-left-radius: 4px; border-top-right-radius: 4px; padding: 8px 20px; margin-right: 2px; font-weight: bold; }
QTabBar::tab:selected { background: #f8fafc; color: #0284c7; border-color: #cbd5e1; border-bottom-color: #f8fafc; }
QTabBar::tab:hover { background: #cbd5e1; }
QPushButton { background-color: #f1f5f9; color: #0284c7; border: 1px solid #cbd5e1; padding: 6px 12px; border-radius: 4px; font-weight: bold; }
QPushButton:hover { background-color: #e2e8f0; border: 1px solid #0284c7; color: #0369a1; }
QLineEdit { background-color: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; color: #334155; padding: 10px 12px; }
QLineEdit:focus { border: 1px solid #0284c7; background-color: #ffffff; }
QFrame.GlassCard { background-color: rgba(248, 250, 252, 0.85); border: 1px solid #cbd5e1; border-radius: 12px; }
QFrame.GlassCard:hover { border: 1px solid #94a3b8; }
QTableWidget { background-color: transparent; gridline-color: #cbd5e1; border: none; font-family: 'Consolas'; font-size: 11px; color: #334155; }
QTableWidget::item { border-bottom: 1px solid #e2e8f0; }
QTableWidget::item:selected { background-color: #e0f2fe; color: #000; }
QHeaderView::section { background-color: #f1f5f9; color: #0284c7; border: none; font-weight: bold; border-bottom: 2px solid #cbd5e1; }
QScrollBar:vertical { background: rgba(0,0,0,0.05); width: 6px; }
QScrollBar::handle:vertical { background: #94a3b8; min-height: 20px; border-radius: 3px; }
QPushButton#ThemeBtn { background-color: transparent; border: none; color: #f59e0b; font-size: 16px; }
QPushButton#ThemeBtn:hover { background-color: rgba(0, 0, 0, 0.05); border-radius: 15px; }
"""