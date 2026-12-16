import logging

import cv2


# Camera configuration
CAMERA_INDEX = 0

FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FRAME_RATE = 10

CAMERA_FORMAT = "YUYV"

LOGGER = logging.getLogger(__name__)

class Camera:

    def __init__(self):
        self._capture = None

    def open(self):
        if self.is_opened():
            return

        capture = cv2.VideoCapture(
            CAMERA_INDEX,
            cv2.CAP_V4L2
        )

        if not capture.isOpened():
            capture.release()
            raise RuntimeError(
                f"Cannot open camera: {CAMERA_INDEX}"
            )

        try:
            capture.set(
                cv2.CAP_PROP_FOURCC,
                cv2.VideoWriter_fourcc(*CAMERA_FORMAT)
            )
            capture.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
            capture.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
            capture.set(cv2.CAP_PROP_FPS, FRAME_RATE)
            if not capture.set(cv2.CAP_PROP_BUFFERSIZE, 1):
                LOGGER.warning("Camera backend does not support a one-frame capture buffer")
        except BaseException:
            capture.release()
            raise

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

        if not success or frame is None or frame.size == 0:
            return False, None

        return True, frame
