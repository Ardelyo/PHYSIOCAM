from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt5.QtGui import QImage, QPixmap, QPainter, QPen
from PyQt5.QtCore import Qt, QPoint, pyqtSignal
import cv2

class VideoWidget(QWidget):
    roi_selected = pyqtSignal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        layout = QVBoxLayout()
        layout.addWidget(self.image_label)
        self.setLayout(layout)
        self.tracking_point = None
        self.selecting_roi = False
        self.roi_start = QPoint()
        self.roi_end = QPoint()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.selecting_roi:
                self.roi_start = event.pos()
                self.roi_end = event.pos()
            else:
                self.tracking_point = event.pos()
            self.update()

    def mouseMoveEvent(self, event):
        if self.selecting_roi and event.buttons() == Qt.LeftButton:
            self.roi_end = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.selecting_roi and event.button() == Qt.LeftButton:
            x1 = min(self.roi_start.x(), self.roi_end.x())
            y1 = min(self.roi_start.y(), self.roi_end.y())
            x2 = max(self.roi_start.x(), self.roi_end.x())
            y2 = max(self.roi_start.y(), self.roi_end.y())
            bbox = (x1, y1, x2 - x1, y2 - y1)
            self.roi_selected.emit(bbox)
            self.selecting_roi = False
            self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        if self.tracking_point:
            painter.setPen(QPen(Qt.red, 5))
            painter.drawPoint(self.tracking_point)
        if self.selecting_roi:
            painter.setPen(QPen(Qt.blue, 2))
            painter.drawRect(self.roi_start.x(), self.roi_start.y(),
                             self.roi_end.x() - self.roi_start.x(),
                             self.roi_end.y() - self.roi_start.y())

    def show_frame(self, frame):
        height, width, channel = frame.shape
        bytes_per_line = 3 * width
        q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
        self.image_label.setPixmap(QPixmap.fromImage(q_image))

    def start_roi_selection(self):
        self.selecting_roi = True
        self.tracking_point = None
        self.update()
