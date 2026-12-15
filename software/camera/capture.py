import cv2


# Camera configuration
CAMERA_DEVICE = "/dev/video0"

FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FRAME_RATE = 10

CAMERA_FORMAT = "YUYV"

class Camera:

    def __init__(self):
        self._capture = None

    def open(self):
        if self.is_opened():
            return

        capture = cv2.VideoCapture(
            CAMERA_DEVICE,
            cv2.CAP_V4L2
        )

        if not capture.isOpened():
            capture.release()
            raise RuntimeError(
                f"Cannot open camera: {CAMERA_DEVICE}"
            )

        capture.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*CAMERA_FORMAT)
        )

        capture.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        capture.set(cv2.CAP_PROP_FPS, FRAME_RATE)

        self._capture = capture

    def is_opened(self):
        return (
            self._capture is not None
            and self._capture.isOpened()
        )

    def release(self):
        if self._capture is not None:
            self._capture.release()
            self._capture = None

    def read(self):
        if not self.is_opened():
            raise RuntimeError("Camera is not open")

        success, frame = self._capture.read()

        if not success:
            return False, None

        return True, frame