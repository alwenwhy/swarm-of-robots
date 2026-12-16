from collections.abc import Iterable

import cv2
import numpy as np

from vision.detector import Detection


def draw_detections(frame: np.ndarray, detections: Iterable[Detection]) -> None:
    height, width = frame.shape[:2]
    font = cv2.FONT_HERSHEY_SIMPLEX
    for detection in detections:
        cv2.rectangle(
            frame, (detection.x1, detection.y1), (detection.x2, detection.y2),
            (0, 255, 0), 2,
        )
        text = f"Person {detection.confidence:.0%}"
        scale = 0.5
        (text_width, text_height), baseline = cv2.getTextSize(text, font, scale, 1)
        scale *= min(1.0, max(1, width - 6) / max(1, text_width),
                     max(1, height - 6) / max(1, text_height + baseline))
        (text_width, text_height), baseline = cv2.getTextSize(text, font, scale, 1)
        label_width = min(width, text_width + 6)
        label_height = min(height, text_height + baseline + 6)
        left = max(0, min(detection.x1, width - label_width))
        top = detection.y1 - label_height
        if top < 0:
            top = detection.y1
        top = max(0, min(top, height - label_height))
        cv2.rectangle(
            frame, (left, top), (left + label_width - 1, top + label_height - 1),
            (0, 0, 0), cv2.FILLED,
        )
        cv2.putText(
            frame, text, (min(width - 1, left + 3), min(height - 1, top + 3 + text_height)),
            font, scale, (255, 255, 255), 1, cv2.LINE_AA,
        )
