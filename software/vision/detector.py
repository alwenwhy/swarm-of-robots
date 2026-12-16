from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass
import logging
from math import ceil, floor
from pathlib import Path
from time import perf_counter
from typing import Any

import cv2
import numpy as np


LOGGER = logging.getLogger(__name__)
DEFAULT_MODEL_PATH = Path("/usr/share/hailo-models/yolov8s_h8l.hef")
CONFIDENCE_THRESHOLD = 0.5
INFERENCE_TIMEOUT_MS = 5000


@dataclass(frozen=True)
class Detection:
    x1: int
    y1: int
    x2: int
    y2: int
    confidence: float

    @property
    def center_x(self) -> float:
        return (self.x1 + self.x2) / 2

    @property
    def center_y(self) -> float:
        return (self.y1 + self.y2) / 2

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1


@dataclass(frozen=True)
class DetectorTimings:
    preprocess_ms: float = 0.0
    inference_ms: float = 0.0
    postprocess_ms: float = 0.0


@dataclass(frozen=True)
class _Letterbox:
    width: int
    height: int
    scale_x: float
    scale_y: float
    left: int
    top: int


class PersonDetector:
    def __init__(
        self,
        model_path: str | Path = DEFAULT_MODEL_PATH,
        confidence_threshold: float = CONFIDENCE_THRESHOLD,
    ) -> None:
        if not 0 <= confidence_threshold <= 1:
            raise ValueError("Confidence threshold must be between 0 and 1")
        self.confidence_threshold = confidence_threshold
        self.model_path = Path(model_path)
        self.timings = DetectorTimings()
        self._resources = ExitStack()
        self._pipeline: Any = None

        if not self.model_path.is_file():
            raise FileNotFoundError(f"Hailo HEF model not found: {self.model_path}")
        try:
            import hailo_platform as hrt
        except ImportError as exc:
            raise RuntimeError(
                "Cannot import hailo_platform. Use the Python environment with "
                "the installed HailoRT, or run with --no-detection."
            ) from exc

        self._hrt = hrt
        self._hef = hrt.HEF(str(self.model_path))
        inputs = self._hef.get_input_vstream_infos()
        outputs = self._hef.get_output_vstream_infos()
        if len(inputs) != 1 or len(outputs) != 1:
            raise ValueError("Expected one NHWC input and one NMS output")
        self.input_info, self.output_info = inputs[0], outputs[0]
        shape = tuple(self.input_info.shape)
        if len(shape) != 3 or shape[2] != 3 or min(shape) <= 0:
            raise ValueError(f"Expected HxWx3 input, got {shape}")
        if self.input_info.format.order != hrt.FormatOrder.NHWC:
            raise ValueError("Expected NHWC input order")
        if self.input_info.format.type != hrt.FormatType.UINT8:
            raise ValueError("Expected UINT8 input")
        if self.output_info.format.order != hrt.FormatOrder.HAILO_NMS_BY_CLASS:
            raise ValueError("Expected HAILO_NMS_BY_CLASS output")
        self.num_classes = self.output_info.nms_shape.number_of_classes
        if self.num_classes != 80:
            raise ValueError(f"Expected 80 COCO classes, got {self.num_classes}")
        self.input_height, self.input_width = shape[:2]
        LOGGER.info(
            "HailoRT %s; HEF input %s %s UINT8, output %s HAILO_NMS_BY_CLASS (%s classes)",
            getattr(hrt, "__version__", "unknown"), self.input_info.name, shape,
            self.output_info.name, self.num_classes,
        )

    def open(self) -> None:
        if self._pipeline is not None:
            return
        hrt = self._hrt
        try:
            with ExitStack() as resources:
                params = hrt.VDevice.create_params()
                params.scheduling_algorithm = hrt.HailoSchedulingAlgorithm.NONE
                device = resources.enter_context(hrt.VDevice(params))
                config = hrt.ConfigureParams.create_from_hef(
                    self._hef, interface=hrt.HailoStreamInterface.PCIe
                )
                groups = device.configure(self._hef, config)
                if len(groups) != 1:
                    raise RuntimeError(f"Expected one network group, got {len(groups)}")
                group = groups[0]
                inputs = hrt.InputVStreamParams.make(
                    group, format_type=hrt.FormatType.UINT8,
                    timeout_ms=INFERENCE_TIMEOUT_MS, queue_size=1,
                )
                outputs = hrt.OutputVStreamParams.make(
                    group, format_type=hrt.FormatType.FLOAT32,
                    timeout_ms=INFERENCE_TIMEOUT_MS, queue_size=1,
                )
                pipeline = resources.enter_context(
                    hrt.InferVStreams(group, inputs, outputs, tf_nms_format=False)
                )
                resources.enter_context(group.activate())
                self._resources = resources.pop_all()
                self._pipeline = pipeline
        except Exception as exc:
            raise RuntimeError(f"Cannot initialize Hailo accelerator: {exc}") from exc

    def _preprocess(self, frame: np.ndarray) -> tuple[np.ndarray, _Letterbox]:
        if (
            not isinstance(frame, np.ndarray) or frame.size == 0
            or frame.ndim != 3 or frame.shape[2] != 3 or frame.dtype != np.uint8
        ):
            raise ValueError("Expected a non-empty BGR uint8 HxWx3 frame")
        height, width = frame.shape[:2]
        ratio = min(self.input_width / width, self.input_height / height)
        scaled_width = max(1, round(width * ratio))
        scaled_height = max(1, round(height * ratio))
        left = (self.input_width - scaled_width) // 2
        top = (self.input_height - scaled_height) // 2
        resized = cv2.resize(frame, (scaled_width, scaled_height))
        padded = cv2.copyMakeBorder(
            resized, top, self.input_height - scaled_height - top,
            left, self.input_width - scaled_width - left,
            cv2.BORDER_CONSTANT, value=(114, 114, 114),
        )
        rgb = cv2.cvtColor(padded, cv2.COLOR_BGR2RGB)
        image = np.ascontiguousarray(rgb[np.newaxis, ...], dtype=np.uint8)
        transform = _Letterbox(
            width, height, scaled_width / width, scaled_height / height, left, top
        )
        return image, transform

    def _inference(self, image: np.ndarray) -> dict[str, Any]:
        try:
            return self._pipeline.infer({self.input_info.name: image})
        except Exception as exc:
            raise RuntimeError(f"Hailo inference failed: {exc}") from exc

    def _postprocess(self, results: dict[str, Any], transform: _Letterbox) -> list[Detection]:
        people = np.asarray(results[self.output_info.name][0][0], dtype=np.float32)
        if people.ndim != 2 or people.shape[1] != 5:
            raise RuntimeError(f"Expected person NMS array (N, 5), got {people.shape}")
        detections = []
        for ymin, xmin, ymax, xmax, score in people:
            if not np.isfinite([ymin, xmin, ymax, xmax, score]).all():
                continue
            if not self.confidence_threshold <= score <= 1:
                continue
            x1 = (float(xmin) * self.input_width - transform.left) / transform.scale_x
            x2 = (float(xmax) * self.input_width - transform.left) / transform.scale_x
            y1 = (float(ymin) * self.input_height - transform.top) / transform.scale_y
            y2 = (float(ymax) * self.input_height - transform.top) / transform.scale_y
            x1, x2 = np.clip([x1, x2], 0, transform.width - 1)
            y1, y2 = np.clip([y1, y2], 0, transform.height - 1)
            if x2 <= x1 or y2 <= y1:
                continue
            detections.append(Detection(
                floor(x1), floor(y1), ceil(x2), ceil(y2), float(score)
            ))
        return detections

    def detect(self, frame: np.ndarray) -> list[Detection]:
        if self._pipeline is None:
            raise RuntimeError("PersonDetector is not open; call open() before detect()")
        start = perf_counter()
        image, transform = self._preprocess(frame)
        preprocessed = perf_counter()
        results = self._inference(image)
        inferred = perf_counter()
        detections = self._postprocess(results, transform)
        finished = perf_counter()
        self.timings = DetectorTimings(
            (preprocessed - start) * 1000,
            (inferred - preprocessed) * 1000,
            (finished - inferred) * 1000,
        )
        return detections

    def close(self) -> None:
        self._pipeline = None
        self._resources.close()

    def __enter__(self) -> PersonDetector:
        self.open()
        return self

    def __exit__(self, *exc_info: Any) -> None:
        self.close()
