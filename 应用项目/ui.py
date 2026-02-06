from datetime import datetime

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
    QPushButton, QFileDialog, QLineEdit, QMessageBox, QMainWindow, QApplication
)

import config
from threads import VideoThread, PreloaderThread
from widgets import GlassCard, StatBox, MultiLineChart, BarChart, SankeyChart


class DashboardPage(QWidget):
    def __init__(self, mode='teacher', model_path="", action_map=None, default_source=config.DEFAULT_VIDEO_SOURCE):
        super().__init__()
        self.mode = mode
        self.model_path = model_path
        self.action_map = action_map or {}
        self.current_source = default_source
        self.default_source = default_source

        self.init_ui()

        self.thread = VideoThread(self.model_path, self.action_map, self.current_source)
        self.thread.change_display_signal.connect(self.update_image)
        self.thread.change_heatmap_signal.connect(self.update_heatmap)
        self.thread.stats_signal.connect(self.update_stats)

        QTimer.singleShot(10, self.thread.start)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        control_layout = QHBoxLayout()
        btn_video = QPushButton("📂 加载视频")
        btn_video.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_video.clicked.connect(self.select_video)

        self.btn_cam = QPushButton("📷 打开摄像头")
        self.btn_cam.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cam.clicked.connect(self.toggle_camera)

        self.lbl_source = QLabel(f"当前源: {self.current_source}")
        self.lbl_source.setStyleSheet("font-size: 10px; margin-left: 10px;")

        control_layout.addWidget(btn_video)
        control_layout.addWidget(self.btn_cam)
        control_layout.addWidget(self.lbl_source)
        control_layout.addStretch()
        layout.addLayout(control_layout)

        grid = QGridLayout()
        grid.setSpacing(5)
        layout.addLayout(grid)

        heatmap_card = GlassCard()
        heatmap_layout = QVBoxLayout(heatmap_card)
        heatmap_layout.setContentsMargins(0, 0, 0, 0)

        hm_title = QLabel("ATTENTION HEATMAP")
        hm_title.setStyleSheet("background: transparent; color: #f97316; font-weight: bold; padding: 5px;")
        heatmap_layout.addWidget(hm_title)

        self.heatmap_label = QLabel()
        self.heatmap_label.setScaledContents(True)
        self.heatmap_label.setMinimumHeight(110)
        self.heatmap_label.setStyleSheet("background-color: #000;")
        heatmap_layout.addWidget(self.heatmap_label)
        grid.addWidget(heatmap_card, 0, 0, 1, 1)

        stats_card = GlassCard()
        stats_layout = QVBoxLayout(stats_card)
        stats_layout.setContentsMargins(4, 2, 4, 2)
        stats_layout.setSpacing(1)

        metrics_title = QLabel("REAL-TIME FOCUS")
        metrics_title.setStyleSheet("font-weight: bold; font-size: 10px; margin: 0px; padding: 0px;")
        stats_layout.addWidget(metrics_title)

        stats_container = QHBoxLayout()
        stats_container.setSpacing(2)

        if self.mode == 'teacher':
            self.box1 = StatBox("INTERACTION", QColor(16, 185, 129))
            self.box2 = StatBox("TEACHING", QColor(56, 189, 248))
            self.box3 = StatBox("STANDING", QColor(239, 68, 68))
        else:
            self.box1 = StatBox("HANDS UP", QColor(16, 185, 129))
            self.box2 = StatBox("READING", QColor(56, 189, 248))
            self.box3 = StatBox("WRITING", QColor(255, 165, 0))

        stats_container.addWidget(self.box1)
        stats_container.addWidget(self.box2)
        stats_container.addWidget(self.box3)
        stats_layout.addLayout(stats_container)

        trend_header = QLabel("FOCUS TREND HISTORY")
        trend_header.setStyleSheet("font-weight: bold; font-size: 9px;")
        stats_layout.addWidget(trend_header)

        self.trend_chart = MultiLineChart(mode=self.mode)
        stats_layout.addWidget(self.trend_chart)
        grid.addWidget(stats_card, 1, 0, 2, 1)

        video_card = GlassCard()
        video_layout = QVBoxLayout(video_card)
        video_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        video_layout.setContentsMargins(0, 0, 0, 0)

        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.video_label.setStyleSheet("background-color: #000; border-radius: 6px; border: none;")
        self.video_label.setFixedSize(960, 540)
        self.video_label.setScaledContents(True)
        video_layout.addWidget(self.video_label)
        grid.addWidget(video_card, 0, 1, 2, 2)

        log_card = GlassCard()
        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(5, 5, 5, 5)

        log_header_box = QHBoxLayout()
        log_title = QLabel("DETECTION LOGS")
        log_title.setStyleSheet("font-weight: bold; color: #0ea5e9;")
        log_header_box.addWidget(log_title)
        log_header_box.addStretch()
        self.log_count_lbl = QLabel("0 EVENTS")
        self.log_count_lbl.setStyleSheet("font-family: Consolas;")
        log_header_box.addWidget(self.log_count_lbl)
        log_layout.addLayout(log_header_box)

        self.log_table = QTableWidget()
        self.log_table.setColumnCount(4)
        self.log_table.setHorizontalHeaderLabels(["TIME", "CLASS", "CONF", "ACTION"])
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.log_table.verticalHeader().setVisible(False)
        self.log_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.log_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        log_layout.addWidget(self.log_table)
        grid.addWidget(log_card, 2, 1, 1, 2)

        bar_card = GlassCard()
        bar_layout = QVBoxLayout(bar_card)
        bar_layout.setContentsMargins(5, 5, 5, 5)
        bar_title = QLabel("BEHAVIOR STATS")
        bar_title.setStyleSheet("font-weight: bold;")
        bar_layout.addWidget(bar_title)

        self.bar_chart = BarChart(mode=self.mode)
        bar_layout.addWidget(self.bar_chart)
        grid.addWidget(bar_card, 0, 3, 1, 1)

        flow_card = GlassCard()
        flow_layout = QVBoxLayout(flow_card)
        flow_layout.setContentsMargins(5, 2, 5, 5)
        flow_layout.setSpacing(2)

        flow_title = QLabel("BEHAVIOR FLOW")
        flow_title.setStyleSheet("font-weight: bold; margin-bottom: 0px;")
        flow_layout.addWidget(flow_title)

        self.sankey_chart = SankeyChart(mode=self.mode)
        flow_layout.addWidget(self.sankey_chart)
        grid.addWidget(flow_card, 1, 3, 2, 1)

        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 4)
        grid.setColumnStretch(2, 4)
        grid.setColumnStretch(3, 2)

    def select_video(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "选择视频文件", "", "Video Files (*.mp4 *.avi *.mkv)")
        if file_name:
            self.change_source(file_name)

    def toggle_camera(self):
        if self.current_source == "Camera 0":
            self.change_source(self.default_source)
        else:
            self.change_source(0)

    def change_source(self, source):
        self.current_source = str(source) if source != 0 else "Camera 0"
        self.lbl_source.setText(f"当前源: {self.current_source}")

        if source == 0:
            self.btn_cam.setText("📷 关闭摄像头")
            self.btn_cam.setStyleSheet(
                "background-color: rgba(239, 68, 68, 0.1); color: #ef4444; border: 1px solid #ef4444;"
            )
        else:
            self.btn_cam.setText("📷 打开摄像头")
            self.btn_cam.setStyleSheet("")

        self.thread.update_source(source)

    def update_image(self, qt_image):
        self.video_label.setPixmap(QPixmap.fromImage(qt_image))

    def update_heatmap(self, qt_image):
        self.heatmap_label.setPixmap(QPixmap.fromImage(qt_image))

    def update_stats(self, data):
        stats = data["stats"]
        detections = data["detections"]
        timestamp = data["timestamp"]

        if self.mode == 'teacher':
            v1 = stats.get('answer', 0) + stats.get('interact', 0) + stats.get('write', 0)
            v2 = stats.get('teacher', 0) + stats.get('guide', 0)
            v3 = stats.get('stand', 0)
        else:
            v1 = stats.get('hand-raising', 0)
            v2 = stats.get('reading', 0)
            v3 = stats.get('writing', 0)

        self.box1.set_value(v1)
        self.box2.set_value(v2)
        self.box3.set_value(v3)

        self.trend_chart.update_values(
            {'interact': v1, 'teaching': v2, 'standing': v3, 'hand': v1, 'read': v2, 'write': v3},
            timestamp
        )

        self.bar_chart.set_values(stats)
        self.sankey_chart.update_values(stats)

        for det in detections:
            self.log_table.insertRow(0)
            item_time = QTableWidgetItem(timestamp)
            item_cls = QTableWidgetItem(det["cls"])
            item_conf = QTableWidgetItem(f"{det['conf']:.2f}")
            item_act = QTableWidgetItem(det["action"])

            if "Interaction" in det["action"] or "Answering" in det["action"]:
                item_act.setForeground(QColor("#10b981"))
            elif "Hand" in det["action"]:
                item_act.setForeground(QColor("#10b981"))

            self.log_table.setItem(0, 0, item_time)
            self.log_table.setItem(0, 1, item_cls)
            self.log_table.setItem(0, 2, item_conf)
            self.log_table.setItem(0, 3, item_act)

        while self.log_table.rowCount() > 20:
            self.log_table.removeRow(20)

        self.log_count_lbl.setText(f"{self.thread.id_counter} EVENTS")

    def update_theme(self):
        self.trend_chart.update()
        self.bar_chart.update()
        self.sankey_chart.update()
        self.box1.on_theme_change()
        self.box2.on_theme_change()
        self.box3.on_theme_change()
        for child in self.findChildren(GlassCard):
            child.update()

    def close(self):
        self.thread.stop()


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("LoginWindow")
        self.setWindowTitle("ClassVision Login")
        self.setFixedSize(1620, 950)
        self.setStyleSheet(config.DARK_STYLESHEET)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.card = GlassCard()
        self.card.setFixedSize(480, 560)

        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(40, 40, 40, 50)
        card_layout.setSpacing(15)

        logo_container = QWidget()
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.logo_bg = QLabel()
        self.logo_bg.setFixedSize(120, 120)
        self.logo_bg.setStyleSheet("""
            background-color: white;
            border-radius: 60px;
            border: 4px solid #0ea5e9;
            qproperty-alignment: AlignCenter;
        """)
        self.logo_bg.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pixmap = QPixmap("hebau.jpg")
        if not pixmap.isNull():
            scaled_pixmap = pixmap.scaled(
                80, 80,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.logo_bg.setPixmap(scaled_pixmap)
        else:
            self.logo_bg.setText("HEBAU")
            self.logo_bg.setStyleSheet("""
                background-color: #0ea5e9;
                color: white;
                font-weight: bold;
                border-radius: 60px;
                font-size: 20px;
            """)

        logo_layout.addWidget(self.logo_bg)
        card_layout.addWidget(logo_container)
        card_layout.addSpacing(10)

        title = QLabel("CLASS<span style='color:#0ea5e9'>VISION</span>")
        title.setFont(QFont("Impact", 36))
        title.setTextFormat(Qt.TextFormat.RichText)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)

        subtitle = QLabel("AI 智慧课堂分析系统")
        subtitle.setStyleSheet("color: #94a3b8; letter-spacing: 2px; font-size: 14px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(30)

        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("用户名 / Username")
        self.user_input.setText("hebau")
        self.user_input.setFixedHeight(45)
        card_layout.addWidget(self.user_input)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("密码 / Password")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setText("hebau")
        self.pass_input.setFixedHeight(45)
        self.pass_input.returnPressed.connect(self.handle_login)
        card_layout.addWidget(self.pass_input)

        card_layout.addSpacing(20)

        btn_login = QPushButton("登 录 / LOGIN")
        btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_login.clicked.connect(self.handle_login)
        btn_login.setFixedHeight(50)
        card_layout.addWidget(btn_login)

        card_layout.addStretch()

        main_layout.addWidget(self.card)

        self.preloader = PreloaderThread()
        self.preloader.start()

    def handle_login(self):
        username = self.user_input.text()
        password = self.pass_input.text()

        if username == "hebau" and password == "hebau":
            self.setCursor(Qt.CursorShape.WaitCursor)
            QApplication.processEvents()
            self.main_window = MainWindow()
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "登录失败", "用户名或密码错误")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ClassVision AI - Dual Dashboard")
        self.setFixedSize(1620, 950)
        self.setStyleSheet(config.DARK_STYLESHEET)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(10, 10, 10, 10)

        self.header = QFrame()
        self.header.setFixedHeight(50)
        self.header.setStyleSheet(
            "background-color: rgba(10, 15, 30, 0.8); border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 8px;"
        )
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(15, 0, 15, 0)

        title_label = QLabel("CLASS<span style='color:#0ea5e9'>VISION</span><span style='color:#a855f7; font-size:10pt; vertical-align:super'>AI</span>")
        title_label.setFont(QFont("Impact", 20))
        title_label.setTextFormat(Qt.TextFormat.RichText)

        self.theme_btn = QPushButton("☀")
        self.theme_btn.setObjectName("ThemeBtn")
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)

        self.time_label = QLabel("00:00:00")
        self.time_label.setFont(QFont("Consolas", 14))
        self.time_label.setStyleSheet("color: #0ea5e9;")

        timer = QTimer(self)
        timer.timeout.connect(lambda: self.time_label.setText(datetime.now().strftime("%H:%M:%S")))
        timer.start(1000)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.theme_btn)
        header_layout.addSpacing(15)
        header_layout.addWidget(self.time_label)
        layout.addWidget(self.header)

        self.tabs = QTabWidget()
        self.tabs.addTab(DashboardPage('teacher', config.TEACHER_MODEL_PATH, config.TEACHER_MAP, config.DEFAULT_VIDEO_SOURCE), "TEACHER DASHBOARD")
        self.tabs.addTab(DashboardPage('student', config.STUDENT_MODEL_PATH, config.STUDENT_MAP, config.DEFAULT_VIDEO_SOURCE), "STUDENT DASHBOARD")
        layout.addWidget(self.tabs)

    def toggle_theme(self):
        config.IS_DARK_MODE = not config.IS_DARK_MODE

        if config.IS_DARK_MODE:
            self.setStyleSheet(config.DARK_STYLESHEET)
            self.theme_btn.setText("☀")
            self.header.setStyleSheet(
                "background-color: rgba(10, 15, 30, 0.8); border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 8px;"
            )
        else:
            self.setStyleSheet(config.LIGHT_STYLESHEET)
            self.theme_btn.setText("🌙")
            self.header.setStyleSheet("background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px;")

        for i in range(self.tabs.count()):
            page = self.tabs.widget(i)
            if isinstance(page, DashboardPage):
                page.update_theme()

    def closeEvent(self, event):
        for i in range(self.tabs.count()):
            self.tabs.widget(i).close()
        super().closeEvent(event)