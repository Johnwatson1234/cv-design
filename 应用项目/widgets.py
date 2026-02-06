import math
from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import (
    QColor, QPainter, QBrush, QPen, QLinearGradient, QFont, QPolygonF, QPainterPath
)
from PyQt6.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel

import config


class GlassCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "GlassCard")

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        corner_c = config.get_theme_color('corner_color')

        w, h = self.width(), self.height()
        len_ = 10
        pen = QPen(corner_c)
        pen.setWidth(2)
        painter.setPen(pen)

        painter.drawLine(0, 0, len_, 0)
        painter.drawLine(0, 0, 0, len_)
        painter.drawLine(w, h, w - len_, h)
        painter.drawLine(w, h, w, h - len_)


class StatBox(QFrame):
    def __init__(self, title, color, parent=None):
        super().__init__(parent)
        self.base_color = color
        self.title_text = title
        self.update_style()

        self.setFixedHeight(45)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title_lbl = QLabel(title)
        self.title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_lbl.setWordWrap(True)

        self.val_lbl = QLabel("0")
        self.val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.val_lbl.setFont(QFont("Impact", 16))

        layout.addWidget(self.title_lbl)
        layout.addWidget(self.val_lbl)
        self.update_labels()

    def update_style(self):
        r, g, b = self.base_color.red(), self.base_color.green(), self.base_color.blue()
        bg_alpha = 0.1 if config.IS_DARK_MODE else 0.15
        border_alpha = 0.3 if config.IS_DARK_MODE else 0.4

        self.setStyleSheet(f"""
            background-color: rgba({r}, {g}, {b}, {bg_alpha});
            border: 1px solid rgba({r}, {g}, {b}, {border_alpha});
            border-radius: 8px;
        """)

    def update_labels(self):
        r, g, b = self.base_color.red(), self.base_color.green(), self.base_color.blue()
        if config.IS_DARK_MODE:
            self.title_lbl.setStyleSheet(
                f"color: rgba({r}, {g}, {b}, 0.9); font-size: 8px; font-weight: bold; text-transform: uppercase;"
            )
            self.val_lbl.setStyleSheet("color: white;")
        else:
            self.title_lbl.setStyleSheet(
                f"color: rgba({r}, {g}, {b}, 1.0); font-size: 8px; font-weight: bold; text-transform: uppercase;"
            )
            self.val_lbl.setStyleSheet("color: #334155;")

    def set_value(self, val):
        self.val_lbl.setText(str(val))

    def on_theme_change(self):
        self.update_style()
        self.update_labels()


class CyberChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.max_points = 50
        self.bg_transparent = True


class MultiLineChart(CyberChart):
    def __init__(self, mode='teacher', parent=None):
        super().__init__(parent)
        self.mode = mode

        if self.mode == 'teacher':
            self.keys = ['interact', 'teaching', 'standing']
            self.colors = {
                'interact': QColor(16, 185, 129),
                'teaching': QColor(56, 189, 248),
                'standing': QColor(239, 68, 68)
            }
        else:
            self.keys = ['hand', 'read', 'write']
            self.colors = {
                'hand': QColor(16, 185, 129),
                'read': QColor(56, 189, 248),
                'write': QColor(255, 165, 0)
            }

        self.data = {k: [] for k in self.keys}
        self.max_points = 50
        self.timestamps = []

        for _ in range(self.max_points):
            for k in self.keys:
                self.data[k].append(0)
            self.timestamps.append("")

    def update_values(self, values_dict, timestamp):
        for k in self.keys:
            self.data[k].append(values_dict.get(k, 0))
            if len(self.data[k]) > self.max_points:
                self.data[k].pop(0)

        self.timestamps.append(timestamp)
        if len(self.timestamps) > self.max_points:
            self.timestamps.pop(0)

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        margin_left = 30
        margin_bottom = 20
        margin_top = 10
        margin_right = 10

        graph_w = w - margin_left - margin_right
        graph_h = h - margin_bottom - margin_top

        all_values = []
        for k in self.keys:
            all_values.extend(self.data[k])

        max_val = max(all_values) if all_values else 10
        if max_val < 5:
            max_val = 5

        axis_color = config.get_theme_color('axis_line')
        text_color = config.get_theme_color('text_secondary')
        grid_color = config.get_theme_color('chart_grid')

        painter.setPen(QPen(axis_color, 1))
        painter.drawLine(margin_left, margin_top, margin_left, h - margin_bottom)
        painter.drawLine(margin_left, h - margin_bottom, w - margin_right, h - margin_bottom)

        font = QFont("Arial", 7)
        painter.setFont(font)
        steps = 5
        for i in range(steps + 1):
            val = i * (max_val / steps)
            y_pos = (h - margin_bottom) - (i / steps) * graph_h
            painter.setPen(text_color)
            painter.drawText(
                QRectF(0, y_pos - 10, margin_left - 5, 20),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                str(int(val))
            )
            if i > 0:
                painter.setPen(QPen(grid_color, 1, Qt.PenStyle.DashLine))
                painter.drawLine(margin_left, int(y_pos), w - margin_right, int(y_pos))

        painter.setPen(text_color)
        if self.timestamps and self.timestamps[-1]:
            painter.drawText(
                QRectF(w - margin_right - 40, h - margin_bottom, 40, 20),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop,
                self.timestamps[-1]
            )
            first_time = next((t for t in self.timestamps if t), "")
            if first_time:
                painter.drawText(
                    QRectF(margin_left, h - margin_bottom, 40, 20),
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                    first_time
                )

        step = graph_w / (self.max_points - 1)
        for key in self.keys:
            points = []
            path = QPolygonF()
            values = self.data[key]

            for i, val in enumerate(values):
                x = margin_left + i * step
                y = (h - margin_bottom) - (val / max_val * graph_h)
                point = QPointF(x, y)
                points.append(point)
                path.append(point)

            if not points:
                continue

            pen = QPen(self.colors[key])
            pen.setWidth(2)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolyline(path)

            last_pt = points[-1]
            painter.setBrush(QBrush(self.colors[key]))
            painter.drawEllipse(last_pt, 2, 2)


class BarChart(CyberChart):
    def __init__(self, mode='teacher', parent=None):
        super().__init__(parent)
        self.mode = mode

        if self.mode == 'teacher':
            self.labels = ['Guide', 'Ans', 'Int', 'Wri', 'Tea', 'Std', 'Scr', 'Brd']
            self.colors = [
                QColor(255, 0, 255), QColor(56, 189, 248), QColor(0, 255, 255),
                QColor(255, 165, 0), QColor(255, 255, 255), QColor(239, 68, 68),
                QColor(148, 163, 184), QColor(71, 85, 105)
            ]
        else:
            self.labels = ['Hand', 'Read', 'Write']
            self.colors = [QColor(16, 185, 129), QColor(56, 189, 248), QColor(255, 165, 0)]

        self.values = [0] * len(self.labels)
        self.max_y = 10

    def set_values(self, stats):
        if self.mode == 'teacher':
            self.values = [
                stats.get('guide', 0), stats.get('answer', 0), stats.get('interact', 0),
                stats.get('write', 0), stats.get('teacher', 0), stats.get('stand', 0),
                stats.get('screen', 0), stats.get('blackboard', 0)
            ]
        else:
            self.values = [stats.get('hand-raising', 0), stats.get('reading', 0), stats.get('writing', 0)]

        current_max = max(self.values) if self.values else 0
        target_max = max(10, current_max + 2)
        self.max_y = self.max_y * 0.9 + target_max * 0.1
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        margin_bottom = 20
        margin_top = 20
        bar_width = (w / len(self.values)) * 0.6
        spacing = (w / len(self.values))

        text_sec = config.get_theme_color('text_secondary')
        text_pri = config.get_theme_color('text_primary')

        for i, (val, label, color) in enumerate(zip(self.values, self.labels, self.colors)):
            x_center = i * spacing + spacing / 2
            x_left = x_center - bar_width / 2

            bar_height = (val / self.max_y) * (h - margin_bottom - margin_top)
            if bar_height < 2:
                bar_height = 2

            y_top = h - margin_bottom - bar_height

            bg_rect = QRectF(x_left, margin_top, bar_width, h - margin_bottom - margin_top)
            bg_alpha = 10 if config.IS_DARK_MODE else 30
            painter.setBrush(QBrush(QColor(128, 128, 128, bg_alpha)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(bg_rect, 4, 4)

            bar_rect = QRectF(x_left, y_top, bar_width, bar_height)
            grad = QLinearGradient(x_left, y_top, x_left, y_top + bar_height)
            c1 = QColor(color)
            c2 = QColor(color)
            c2.setAlpha(100)
            grad.setColorAt(0, c1)
            grad.setColorAt(1, c2)
            painter.setBrush(QBrush(grad))
            painter.drawRoundedRect(bar_rect, 4, 4)

            painter.setPen(text_sec)
            painter.setFont(QFont("Consolas", 8))
            text_rect = QRectF(i * spacing, h - margin_bottom, spacing, margin_bottom)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, label)

            painter.setPen(text_pri)
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            val_rect = QRectF(i * spacing, y_top - 20, spacing, 20)
            painter.drawText(val_rect, Qt.AlignmentFlag.AlignCenter, str(val))


class SankeyChart(QWidget):
    def __init__(self, mode='teacher', parent=None):
        super().__init__(parent)
        self.mode = mode
        self.stats = {}

        if self.mode == 'teacher':
            self.colors_l3 = [
                QColor(255, 0, 255), QColor(56, 189, 248), QColor(0, 255, 255),
                QColor(255, 165, 0), QColor(255, 255, 255), QColor(239, 68, 68),
                QColor(148, 163, 184), QColor(71, 85, 105)
            ]
            self.legend_labels = ['Guide', 'Ans', 'Int', 'Write', 'Teach', 'Stand', 'Scr', 'Board']
        else:
            self.colors_l3 = [QColor(16, 185, 129), QColor(56, 189, 248), QColor(255, 165, 0)]
            self.legend_labels = ['Hand', 'Read', 'Write']

    def update_values(self, stats):
        self.stats = stats
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        total = self.stats.get('total', 1)
        if total == 0:
            total = 1

        margin_x = 40
        margin_y = 35

        text_sec = config.get_theme_color('text_secondary')

        painter.setFont(QFont("Arial", 6))
        box_size = 6
        cols = 4
        cell_w = (w - 20) / cols
        cell_h = 10
        start_y = 0

        for i, (label, color) in enumerate(zip(self.legend_labels, self.colors_l3)):
            row = i // cols
            col = i % cols
            x = 10 + col * cell_w
            y = start_y + row * cell_h
            painter.setBrush(QBrush(color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRect(QRectF(x, y + 2, box_size, box_size))
            painter.setPen(text_sec)
            painter.drawText(
                QRectF(x + 10, y, cell_w - 10, cell_h),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                label
            )

        col_width = (w - 2 * margin_x) / 2
        x1, x2, x3 = margin_x, margin_x + col_width, w - margin_x
        node_w = 10
        h1_total = h - 2 * margin_y
        y1_top = margin_y

        bg_alpha = 50 if config.IS_DARK_MODE else 80
        painter.setBrush(QBrush(QColor(128, 128, 128, bg_alpha)))
        painter.setPen(Qt.PenStyle.NoPen)

        if self.mode == 'teacher':
            painter.drawRect(QRectF(x1, y1_top, node_w, h1_total))
            self.paint_teacher_flow(painter, h1_total, y1_top, x1, x2, x3, node_w, margin_y)
        else:
            self.paint_student_flow(painter, h1_total, y1_top, x1, x2, x3, node_w, margin_y)

    def paint_student_flow(self, painter, h1_total, y1_top, x1, x2, x3, node_w, margin_y):
        grad = QLinearGradient(x1, y1_top, x1 + node_w, y1_top)
        grad.setColorAt(0, config.get_theme_color('sankey_total_bg_1'))
        grad.setColorAt(1, config.get_theme_color('sankey_total_bg_2'))
        painter.setBrush(QBrush(grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(QRectF(x1, y1_top, node_w, h1_total), 4, 4)

        vals = [self.stats.get('hand-raising', 0), self.stats.get('reading', 0), self.stats.get('writing', 0)]
        current_sum = sum(vals)

        y_curr = y1_top
        y_source_accum = y1_top

        gap = 10
        available_h = h1_total - (len(vals) - 1) * gap
        if available_h < 0:
            available_h = h1_total

        lbl_color = config.get_theme_color('text_primary')

        for val, color in zip(vals, self.colors_l3):
            if val == 0:
                continue

            if current_sum > 0:
                h_dest = (val / current_sum) * available_h
                h_source = (val / current_sum) * h1_total
            else:
                h_dest = 0
                h_source = 0

            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(QRectF(x3 - node_w, y_curr, node_w, h_dest), 2, 2)

            self.draw_sankey_link(
                painter,
                x1 + node_w, y_source_accum, h_source,
                x3 - node_w, y_curr, h_dest,
                color
            )

            painter.setPen(lbl_color)
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            painter.drawText(
                QRectF(x3 - node_w - 80, y_curr, 70, h_dest),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                str(val)
            )

            y_curr += h_dest + gap
            y_source_accum += h_source

        painter.setPen(lbl_color)
        painter.setFont(QFont("Impact", 12))
        painter.drawText(QRectF(x1, y1_top - 25, node_w + 20, 20), Qt.AlignmentFlag.AlignLeft, "TOTAL")

    def paint_teacher_flow(self, painter, h1_total, y1_top, x1, x2, x3, node_w, margin_y):
        count_tea = self.stats.get('teacher', 0) + self.stats.get('guide', 0)
        count_stu = (
            self.stats.get('answer', 0) + self.stats.get('interact', 0) +
            self.stats.get('write', 0) + self.stats.get('stand', 0)
        )
        count_env = self.stats.get('screen', 0) + self.stats.get('blackboard', 0)

        total_people = count_tea + count_stu + count_env
        if total_people == 0:
            total_people = 1

        h2_tea = (count_tea / total_people) * h1_total
        h2_stu = (count_stu / total_people) * h1_total
        h2_env = (count_env / total_people) * h1_total
        gap = 20

        if count_tea > 0:
            h2_tea = max(h2_tea, 10)
        if count_stu > 0:
            h2_stu = max(h2_stu, 10)
        if count_env > 0:
            h2_env = max(h2_env, 10)

        h2_content = h2_tea + h2_stu + h2_env + gap * 2
        y2_start = max(margin_y, margin_y + (h1_total - h2_content) / 2)

        y2_tea_top = y2_start
        y2_stu_top = y2_start + h2_tea + gap
        y2_env_top = y2_stu_top + h2_stu + gap

        painter.setBrush(QBrush(QColor(255, 255, 255)))
        painter.drawRect(QRectF(x2 - node_w / 2, y2_tea_top, node_w, h2_tea))
        painter.setBrush(QBrush(QColor(56, 189, 248)))
        painter.drawRect(QRectF(x2 - node_w / 2, y2_stu_top, node_w, h2_stu))
        painter.setBrush(QBrush(QColor(148, 163, 184)))
        painter.drawRect(QRectF(x2 - node_w / 2, y2_env_top, node_w, h2_env))

        link_alpha = 80
        c_white = QColor(255, 255, 255, link_alpha) if config.IS_DARK_MODE else QColor(200, 200, 200, link_alpha)

        self.draw_sankey_link(painter, x1 + node_w, y1_top, h2_tea, x2 - node_w / 2, y2_tea_top, h2_tea, c_white)
        self.draw_sankey_link(painter, x1 + node_w, y1_top + h2_tea, h2_stu, x2 - node_w / 2, y2_stu_top, h2_stu, QColor(56, 189, 248, link_alpha))
        self.draw_sankey_link(painter, x1 + node_w, y1_top + h2_tea + h2_stu, h2_env, x2 - node_w / 2, y2_env_top, h2_env, QColor(148, 163, 184, link_alpha))

        self.draw_sub_links(
            painter,
            [self.stats.get('guide', 0), self.stats.get('teacher', 0)],
            [self.colors_l3[0], self.colors_l3[4]],
            y2_tea_top, h2_tea, x2, x3, node_w
        )

        self.draw_sub_links(
            painter,
            [self.stats.get('answer', 0), self.stats.get('interact', 0), self.stats.get('write', 0), self.stats.get('stand', 0)],
            [self.colors_l3[1], self.colors_l3[2], self.colors_l3[3], self.colors_l3[5]],
            y2_stu_top, h2_stu, x2, x3, node_w
        )

        self.draw_sub_links(
            painter,
            [self.stats.get('screen', 0), self.stats.get('blackboard', 0)],
            [self.colors_l3[6], self.colors_l3[7]],
            y2_env_top, h2_env, x2, x3, node_w
        )

        lbl_color = config.get_theme_color('text_primary')
        painter.setPen(lbl_color)
        painter.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        painter.drawText(QRectF(x2 - 30, y2_tea_top - 20, 60, 20), Qt.AlignmentFlag.AlignCenter, "TEACH")
        painter.drawText(QRectF(x2 - 30, y2_stu_top - 20, 60, 20), Qt.AlignmentFlag.AlignCenter, "STUDENT")
        painter.drawText(QRectF(x2 - 30, y2_env_top - 20, 60, 20), Qt.AlignmentFlag.AlignCenter, "OBJECT")

    def draw_sub_links(self, painter, vals, colors, y_start, h_total, x2, x3, node_w):
        total = sum(vals)
        if total == 0:
            return

        y_curr = y_start
        y_out = y_start

        lbl_color = config.get_theme_color('text_secondary')

        for val, color in zip(vals, colors):
            if val == 0:
                continue
            h_seg = (val / total) * h_total

            painter.setBrush(QBrush(color))
            painter.drawRect(QRectF(x3 - node_w, y_curr, node_w, h_seg))
            self.draw_sankey_link(painter, x2 + node_w / 2, y_out, h_seg, x3 - node_w, y_curr, h_seg, color)

            painter.setPen(lbl_color)
            painter.setFont(QFont("Arial", 8))
            painter.drawText(QRectF(x3 - 50, y_curr, 40, h_seg),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(val))
            y_curr += h_seg
            y_out += h_seg

    def draw_sankey_link(self, painter, x1, y1, h1, x2, y2, h2, color):
        if h1 <= 0 or h2 <= 0:
            return
        path = QPainterPath()
        path.moveTo(x1, y1)
        ctrl1_x = x1 + (x2 - x1) / 2
        ctrl2_x = x1 + (x2 - x1) / 2
        path.cubicTo(ctrl1_x, y1, ctrl2_x, y2, x2, y2)
        path.lineTo(x2, y2 + h2)
        path.cubicTo(ctrl2_x, y2 + h2, ctrl1_x, y1 + h1, x1, y1 + h1)
        path.closeSubpath()

        c = QColor(color)
        if c.alpha() == 255:
            c.setAlpha(80)
        painter.setBrush(QBrush(c))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(path)