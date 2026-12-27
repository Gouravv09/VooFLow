
import sys
import math
import time

from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtCore import (
    Qt, QTimer, QPointF, QRect,
    QPropertyAnimation, QEasingCurve,
    QParallelAnimationGroup
)
from PySide6.QtGui import (
    QPainter, QColor, QPen, QBrush,
    QLinearGradient, QPainterPath, QFont
)


class VooFlowIsland(QWidget):

    def __init__(self):
        super().__init__()

        self.W = 620
        self.H = 201

        self.setFixedSize(self.W, self.H)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)

        screen = QApplication.primaryScreen().availableGeometry()

        self.target_x = (screen.width() - self.W) // 2
        self.target_y = 0

        self.move(self.target_x, -self.H)

        self.recording = False
        self.volume = 0.0
        self.started_at = None
        self.phase = 0
        self.hover_close = False
        self.closing = False

        # Animation refresh
        self.refresh = QTimer(self)
        self.refresh.timeout.connect(self.animate)
        self.refresh.start(35)

        # Long press Escape
        self.esc_timer = QTimer(self)
        self.esc_timer.setSingleShot(True)
        self.esc_timer.timeout.connect(self.close_animated)

        # Entrance animation
        self.entrance = QPropertyAnimation(self, b"pos")
        self.entrance.setDuration(700)
        self.entrance.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Exit animation
        self.exit_group = QParallelAnimationGroup(self)

        self.exit_position = QPropertyAnimation(self, b"pos")
        self.exit_position.setDuration(450)
        self.exit_position.setEasingCurve(QEasingCurve.Type.InCubic)

        self.exit_size = QPropertyAnimation(self, b"size")
        self.exit_size.setDuration(450)
        self.exit_size.setEasingCurve(QEasingCurve.Type.InCubic)

        self.exit_group.addAnimation(self.exit_position)
        self.exit_group.addAnimation(self.exit_size)
        self.exit_group.finished.connect(self.close)

    def show_island(self):
        self.show()
        self.raise_()
        self.activateWindow()
        self.setFocus()

        self.entrance.setStartValue(QPointF(self.target_x, -self.H).toPoint())
        self.entrance.setEndValue(QPointF(self.target_x, self.target_y).toPoint())
        self.entrance.start()

    def animate(self):
        self.phase += 1
        self.update()

    # These will be connected to the real microphone later.
    def set_recording(self, active):
        self.recording = active

        if active:
            self.started_at = time.time()
        else:
            self.started_at = None
            self.volume = 0

        self.update()

    def set_volume(self, value):
        self.volume = max(0.0, min(1.0, value))
        self.update()

    def close_animated(self):
        if self.closing:
            return

        self.closing = True

        # Retract towards the close button, then disappear upwards.
        current = self.geometry()

        end_x = current.x() + int(self.W * 0.80)
        end_y = current.y() - 20

        self.exit_position.setStartValue(current.topLeft())
        self.exit_position.setEndValue(QPointF(end_x, end_y).toPoint())

        self.exit_size.setStartValue(current.size())
        self.exit_size.setEndValue(self.size().scaled(
            5, 5, Qt.AspectRatioMode.IgnoreAspectRatio
        ))

        self.exit_group.start()

    def draw_microphone(self, p):

        # Main metallic microphone body
        metal = QLinearGradient(170, 115, 230, 235)
        metal.setColorAt(0.0, QColor("#45494C"))
        metal.setColorAt(0.2, QColor("#E6E8E8"))
        metal.setColorAt(0.45, QColor("#777E81"))
        metal.setColorAt(0.7, QColor("#F1F2F2"))
        metal.setColorAt(1.0, QColor("#555B5E"))

        p.setBrush(QBrush(metal))
        p.setPen(QPen(QColor("#777D80"), 2))
        p.drawRoundedRect(174, 116, 58, 118, 28, 28)

        # Grille texture
        p.setPen(QPen(QColor("#555A5D"), 1))

        for y in range(126, 180, 5):
            p.drawLine(181, y, 225, y)

        for x in range(184, 225, 5):
            p.drawLine(x, 121, x, 179)

        # Bright metal bands
        p.setPen(QPen(QColor("#DDE0E1"), 3))
        p.drawLine(174, 177, 232, 177)
        p.drawLine(178, 188, 228, 188)

        # Microphone frame
        p.setPen(QPen(QColor("#9DA2A4"), 3))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawArc(163, 139, 80, 113, 180 * 16, 180 * 16)

        # Stand
        p.setPen(QPen(QColor("#B8BDBF"), 5))
        p.drawLine(203, 236, 203, 264)
        p.drawLine(185, 264, 221, 264)

        p.setBrush(QColor("#B8BDBF"))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(184, 261, 38, 7)

    def paintEvent(self, event):

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw at original reference proportions
        p.scale(self.W / 991, self.H / 321)

        # Main trapezoid panel
        panel = QPainterPath()
        panel.moveTo(55, 66)
        panel.lineTo(958, 66)
        panel.lineTo(895, 280)

        panel.cubicTo(887, 307, 865, 321, 835, 321)
        panel.lineTo(145, 321)
        panel.cubicTo(115, 321, 93, 307, 85, 280)
        panel.closeSubpath()

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#111113"))
        p.drawPath(panel)

        # Microphone
        self.draw_microphone(p)

        # VooFlow wordmark
        p.setPen(QColor("#FFFFFF"))
        p.setFont(QFont("Segoe UI", 57, QFont.Weight.Medium))
        p.drawText(296, 170, "VooFlow")

        # Timer
        if self.recording and self.started_at:
            elapsed = int(time.time() - self.started_at)
            timer = f"{elapsed // 60}:{elapsed % 60:02d}"
        else:
            timer = "0:00"

        p.setPen(QColor("#55555B"))
        p.setFont(QFont("Segoe UI", 40, QFont.Weight.DemiBold))
        p.drawText(575, 168, timer)

        # Status indicator
        dot = QColor("#FF3545") if self.recording else QColor("#36D17C")

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(dot)
        p.drawEllipse(650, 146, 13, 13)

        # Waveform
        p.setPen(QPen(
            QColor("#49494E"),
            9,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap
        ))

        heights = [
            42, 30, 50, 25, 36, 20, 34, 53,
            75, 44, 32, 48, 29, 23, 43, 32,
            25, 39, 52, 31, 59, 43, 70
        ]

        for i, base in enumerate(heights):

            if self.recording:
                wave = abs(math.sin(
                    i * 0.8 + self.phase * 0.15
                ))

                height = base * (0.25 + wave * 0.75)
                height *= 0.3 + self.volume * 1.3
            else:
                height = 5

            x = 305 + i * 17
            center = 245

            p.drawLine(
                QPointF(x, center - height),
                QPointF(x, center + height)
            )

        # Close button
        p.setPen(Qt.PenStyle.NoPen)

        close_color = (
            QColor("#39393D")
            if self.hover_close
            else QColor("#252527")
        )

        p.setBrush(close_color)
        p.drawEllipse(730, 112, 146, 146)

        # Close cross
        p.setPen(QPen(
            QColor("#FFFFFF"),
            9,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap
        ))

        p.drawLine(782, 166, 824, 207)
        p.drawLine(824, 166, 782, 207)

        p.end()

    def mouseMoveEvent(self, event):

        pos = event.position()

        # Close button position in scaled coordinates
        x = pos.x() * 991 / self.W
        y = pos.y() * 321 / self.H

        self.hover_close = (
            (x - 803) ** 2 + (y - 185) ** 2
        ) < 73 ** 2

        self.update()

    def mousePressEvent(self, event):

        pos = event.position()

        x = pos.x() * 991 / self.W
        y = pos.y() * 321 / self.H

        distance = (x - 803) ** 2 + (y - 185) ** 2

        if distance < 73 ** 2:
            self.close_animated()

    def keyPressEvent(self, event):

        if event.key() == Qt.Key.Key_Escape:
            if not event.isAutoRepeat():
                self.esc_timer.start(1500)

    def keyReleaseEvent(self, event):

        if event.key() == Qt.Key.Key_Escape:
            self.esc_timer.stop()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    island = VooFlowIsland()
    island.show_island()

    sys.exit(app.exec())
