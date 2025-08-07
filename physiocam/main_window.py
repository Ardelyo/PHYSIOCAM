from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QPushButton, QFileDialog, QHBoxLayout, QInputDialog, QLabel, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtCore import QTimer
from .video_widget import VideoWidget
from .tracker import Tracker
from .plot_widget import PlotWidget
from .object_detector import ObjectDetector
import cv2
import numpy as np

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('PhysioCam')
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        self.video_widget = VideoWidget()
        self.layout.addWidget(self.video_widget)
        self.video_widget.roi_selected.connect(self.handle_roi_selection)

        self.plot_widget = PlotWidget()
        self.layout.addWidget(self.plot_widget)

        self.controls_layout = QHBoxLayout()
        self.open_button = QPushButton('Open Video')
        self.open_button.clicked.connect(self.open_video)
        self.controls_layout.addWidget(self.open_button)

        self.play_button = QPushButton('Play')
        self.play_button.clicked.connect(self.play_pause)
        self.controls_layout.addWidget(self.play_button)

        self.next_frame_button = QPushButton('Next Frame')
        self.next_frame_button.clicked.connect(self.next_frame)
        self.controls_layout.addWidget(self.next_frame_button)

        self.calibrate_button = QPushButton('Calibrate')
        self.calibrate_button.clicked.connect(self.calibrate)
        self.controls_layout.addWidget(self.calibrate_button)

        self.auto_track_button = QPushButton('Auto Track')
        self.auto_track_button.clicked.connect(self.auto_track)
        self.controls_layout.addWidget(self.auto_track_button)

        self.layout.addLayout(self.controls_layout)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.play_video)
        self.is_playing = False
        self.tracker = Tracker()
        self.bbox = None
        self.scale = None
        self.tracking_data = []
        self.object_detector = ObjectDetector()
        self.tracking_mode = 'manual'
        self.mass = None

    def open_video(self):
        file_name, _ = QFileDialog.getOpenFileName(self, 'Open Video', '', 'Video Files (*.mp4 *.avi *.mov)')
        if file_name:
            self.cap = cv2.VideoCapture(file_name)
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.play_video()

    def play_video(self):
        ret, frame = self.cap.read()
        if ret:
            if self.bbox is not None:
                success, self.bbox = self.tracker.update(frame)
                if success:
                    p1 = (int(self.bbox[0]), int(self.bbox[1]))
                    p2 = (int(self.bbox[0] + self.bbox[2]), int(self.bbox[1] + self.bbox[3]))
                    cv2.rectangle(frame, p1, p2, (255, 0, 0), 2, 1)
                    center_x = self.bbox[0] + self.bbox[2] / 2
                    center_y = self.bbox[1] + self.bbox[3] / 2
                    if self.scale:
                        center_x *= self.scale
                        center_y *= self.scale
                    self.tracking_data.append((center_x, center_y))
            self.video_widget.show_frame(frame)
        else:
            self.update_plots()

    def play_pause(self):
        if self.is_playing:
            self.timer.stop()
            self.play_button.setText('Play')
            self.update_plots()
        else:
            self.timer.start(int(1000/self.fps))
            self.play_button.setText('Pause')
        self.is_playing = not self.is_playing

    def next_frame(self):
        if self.cap:
            self.play_video()

    def mousePressEvent(self, event):
        if self.tracking_mode == 'manual' and event.button() == Qt.LeftButton and self.cap:
            self.video_widget.start_roi_selection()

    def calibrate(self):
        if self.cap:
            self.tracking_mode = 'calibrate'
            self.video_widget.start_roi_selection()

    def auto_track(self):
        self.tracking_mode = 'auto'
        if self.cap:
            ret, frame = self.cap.read()
            if ret:
                objects = self.object_detector.detect(frame)
                if len(objects) > 0:
                    self.bbox = tuple(objects[0])
                    self.tracker.init(frame, self.bbox)

    def handle_roi_selection(self, bbox):
        if self.tracking_mode == 'manual':
            self.bbox = bbox
            ret, frame = self.cap.read()
            if ret:
                self.tracker.init(frame, self.bbox)
        elif self.tracking_mode == 'calibrate':
            pixel_length = bbox[2] # Assuming width of the selected ROI is the length
            if pixel_length == 0:
                QMessageBox.warning(self, "Calibration Error", "Please select a region with a non-zero width for calibration.")
                self.tracking_mode = 'manual' # Reset mode
                return
            real_length, ok = QInputDialog.getDouble(self, 'Calibration', 'Enter real length:')
            if ok:
                self.scale = real_length / pixel_length
            self.tracking_mode = 'manual' # Reset mode after calibration

    def update_plots(self):
        if self.tracking_data:
            data = np.array(self.tracking_data)
            t = np.arange(len(data)) / self.fps
            
            self.plot_widget.figure.clear()

            # Position plots
            ax1 = self.plot_widget.figure.add_subplot(321)
            ax1.plot(t, data[:, 0])
            ax1.set_xlabel('Time (s)')
            ax1.set_ylabel('Position x')
            ax2 = self.plot_widget.figure.add_subplot(322)
            ax2.plot(t, data[:, 1])
            ax2.set_xlabel('Time (s)')
            ax2.set_ylabel('Position y')

            # Velocity and acceleration plots
            if len(data) > 1:
                vx = np.gradient(data[:, 0], t)
                vy = np.gradient(data[:, 1], t)
                ax3 = self.plot_widget.figure.add_subplot(323)
                ax3.plot(t, vx, label='vx')
                ax3.plot(t, vy, label='vy')
                ax3.set_xlabel('Time (s)')
                ax3.set_ylabel('Velocity')
                ax3.legend()

                if len(vx) > 1:
                    ax = np.gradient(vx, t)
                    ay = np.gradient(vy, t)
                    ax4 = self.plot_widget.figure.add_subplot(324)
                    ax4.plot(t, ax, label='ax')
                    ax4.plot(t, ay, label='ay')
                    ax4.set_xlabel('Time (s)')
                    ax4.set_ylabel('Acceleration')
                    ax4.legend()

            # Energy plots
            if self.mass and len(data) > 1:
                ke = 0.5 * self.mass * (vx**2 + vy**2)
                pe = self.mass * 9.81 * data[:, 1] # Assuming g = 9.81 m/s^2
                te = ke + pe
                ax5 = self.plot_widget.figure.add_subplot(325)
                ax5.plot(t, ke, label='KE')
                ax5.plot(t, pe, label='PE')
                ax5.plot(t, te, label='TE')
                ax5.set_xlabel('Time (s)')
                ax5.set_ylabel('Energy (J)')
                ax5.legend()

            self.plot_widget.canvas.draw()
            self.update_equations()

    def update_equations(self):
        if len(self.tracking_data) > 1:
            data = np.array(self.tracking_data)
            t = np.arange(len(data)) / self.fps
            vx = np.gradient(data[:, 0], t)
            vy = np.gradient(data[:, 1], t)
            v0x = vx[0]
            v0y = vy[0]
            v0 = np.sqrt(v0x**2 + v0y**2)
            theta = np.arctan2(v0y, v0x) * 180 / np.pi
            self.equations_label.setText(f'Initial velocity: {v0:.2f} m/s, Launch angle: {theta:.2f} degrees')

    def get_mass(self):
        mass, ok = QInputDialog.getDouble(self, 'Mass', 'Enter mass (kg):')
        if ok:
            self.mass = mass
