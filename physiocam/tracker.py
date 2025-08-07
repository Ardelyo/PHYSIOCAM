import cv2

class Tracker:
    def __init__(self):
        self.tracker = None

    def init(self, frame, bbox):
        self.tracker = cv2.TrackerCSRT_create()
        self.tracker.init(frame, bbox)

    def update(self, frame):
        success, bbox = self.tracker.update(frame)
        return success, bbox
