import argparse
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_address
import logging
from math import isfinite
import re
from threading import Condition, Event, Lock, Thread
from time import perf_counter

import cv2

from camera.capture import Camera
from vision.detector import PersonDetector
from vision.drawing import draw_detections


LOGGER = logging.getLogger(__name__)

HOST = "0.0.0.0"
PORT = 8000

JPEG_QUALITY = 80
FRAME_WAIT_TIMEOUT = 5
CAMERA_FAILURE_TIMEOUT = 5

UART_LOCK = Lock()


def send_command(uart, command, *, close=False):
    if command.startswith(b"M "):
        _, left, right = command.split()
        command = b"M %s %s" % (right, left)
    line = command + b"\n"
    with UART_LOCK:
        try:
            return uart.write(line) == len(line)
        except OSError as exc:
            LOGGER.warning("UART: %s", exc)
            return False
        finally:
            if close:
                uart.close()


class FrameBuffer:

    def __init__(self):
        self.condition = Condition()
        self.frame = None
        self.sequence = 0
        self.closed = False
        self.error: Exception | None = None

    def publish(self, frame):
        with self.condition:
            if self.closed:
                return
            self.frame = frame
            self.sequence += 1
            self.condition.notify_all()

    def close(self) -> None:
        with self.condition:
            self.closed = True
            self.frame = None
            self.condition.notify_all()

    def get_latest(self):
        with self.condition:
            return self.frame

    def wait_for_next(self, last_sequence):
        with self.condition:
            self.condition.wait_for(
                lambda: self.closed or self.sequence > last_sequence,
                timeout=FRAME_WAIT_TIMEOUT
            )

            if self.closed or self.sequence <= last_sequence:
                return None, last_sequence

            return self.frame, self.sequence

class StreamHandler(BaseHTTPRequestHandler):

    frames = None

    def do_POST(self):
        if self.path != "/api/cmd":
            return self.send_error(404)
        if not ip_address(self.client_address[0]).is_private:
            return self.send_error(403)
        size = self.headers.get("Content-Length")
        if size not in ("4", "5", "6", "7"):
            return self.send_error(400)
        self.connection.settimeout(0.2)
        command = self.rfile.read(int(size))
        if len(command) != int(size) or not re.fullmatch(rb"STOP|M (-1|0|1) (-1|0|1)", command):
            return self.send_error(400)
        if self.server.uart is None:
            return self.send_error(503, "UART unavailable")
        if not send_command(self.server.uart, command):
            return self.send_error(502, "UART write failed")
        self.send_response_only(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_GET(self):

        if self.path == "/":

            page = b"""
            <!DOCTYPE html>
            <html lang="ru">
            <head>
                <meta charset="UTF-8">
                <title>Roi Camera</title>
                <style>
                    body {
                        background: #181818;
                        color: white;
                        text-align: center;
                        font-family: sans-serif;
                    }

                    img {
                        max-width: 90%;
                        height: auto;
                    }
                </style>
            </head>
            <body>
                <h1>Roi Camera</h1>
                <img src="/stream.mjpg">
            </body>
            </html>
            """

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

        elif self.path == "/snapshot":

            frame = self.frames.get_latest()

            if frame is None:
                self.send_error(503, "No frame available")
                return

            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Content-Length", str(len(frame)))
            self.end_headers()
            self.wfile.write(frame)

        elif self.path == "/stream.mjpg":

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "multipart/x-mixed-replace; boundary=FRAME"
            )
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()

            last_sequence = 0

            try:
                while True:

                    frame, last_sequence = self.frames.wait_for_next(
                        last_sequence
                    )

                    if frame is None:
                        if self.frames.closed:
                            return
                        continue

                    self.wfile.write(b"--FRAME\r\n")
                    self.wfile.write(b"Content-Type: image/jpeg\r\n")
                    self.wfile.write(
                        f"Content-Length: {len(frame)}\r\n\r\n".encode()
                    )
                    self.wfile.write(frame)
                    self.wfile.write(b"\r\n")

            except (BrokenPipeError, ConnectionResetError):
                pass

        else:
            self.send_error(404)

def capture_loop(
    camera: Camera,
    frames: FrameBuffer,
    stop_event: Event,
    detector: PersonDetector | None = None,
    stats_interval: float = 5.0,
) -> None:
    started = perf_counter()
    count = 0
    failed_since = None
    try:
        while not stop_event.is_set():
            success, frame = camera.read()
            if not success or frame is None or frame.size == 0:
                now = perf_counter()
                if failed_since is None:
                    failed_since = now
                    LOGGER.warning("Camera returned an empty frame; retrying")
                elif now - failed_since >= CAMERA_FAILURE_TIMEOUT:
                    raise RuntimeError("Camera has returned no valid frames for 5 seconds")
                stop_event.wait(0.02)
                continue
            failed_since = None

            if detector is not None:
                detections = detector.detect(frame)
                draw_detections(frame, detections)

            success, encoded = cv2.imencode(
                ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
            )
            if not success:
                raise RuntimeError("Cannot encode camera frame as JPEG")
            frames.publish(encoded.tobytes())
            count += 1
            now = perf_counter()
            elapsed = now - started
            if stats_interval > 0 and elapsed >= stats_interval:
                LOGGER.info("Stream %.2f FPS", count / elapsed)
                if detector is not None:
                    timing = detector.timings
                    LOGGER.info(
                        "Last frame: preprocess %.2f ms, inference %.2f ms, postprocess %.2f ms",
                        timing.preprocess_ms, timing.inference_ms, timing.postprocess_ms,
                    )
                started, count = now, 0
    except Exception as exc:
        LOGGER.exception("Camera processing stopped: %s", exc)
        frames.error = exc
    finally:
        stop_event.set()
        frames.close()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="USB camera stream with Hailo person detection")
    parser.add_argument("--uart", default="/dev/ttyAMA0", help="Arduino Nano serial port")
    parser.add_argument("--no-detection", action="store_true", help="Stream without loading HailoRT")
    parser.add_argument("--model", default="/usr/share/hailo-models/yolov8s_h8l.hef", help="YOLOv8 COCO HEF path")
    parser.add_argument("--confidence", type=float, default=0.5, help="Person confidence threshold (0..1)")
    parser.add_argument("--stats-interval", type=float, default=5.0, help="Log FPS and timings every N seconds; 0 disables")
    args = parser.parse_args(argv)
    if not 0 <= args.confidence <= 1:
        parser.error("--confidence must be between 0 and 1")
    if not isfinite(args.stats_interval) or args.stats_interval < 0:
        parser.error("--stats-interval must be finite and non-negative")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    camera = Camera()
    frames = FrameBuffer()
    stop_event = Event()
    StreamHandler.frames = frames

    try:
        with ExitStack() as resources:
            resources.callback(camera.release)
            camera.open()
            detector = None
            if not args.no_detection:
                detector = PersonDetector(args.model, args.confidence)
                resources.callback(detector.close)
                detector.open()

            server = resources.enter_context(ThreadingHTTPServer((HOST, PORT), StreamHandler))
            try:
                import serial
                server.uart = serial.Serial(args.uart, 115200, write_timeout=0.05)
            except (ImportError, OSError) as exc:
                server.uart = None
                LOGGER.warning("Track control unavailable: %s", exc)
            else:
                resources.callback(send_command, server.uart, b"STOP", close=True)
                send_command(server.uart, b"STOP")
            server.daemon_threads = True
            server.timeout = 0.5
            capture_thread = Thread(
                target=capture_loop,
                args=(camera, frames, stop_event, detector, args.stats_interval),
                daemon=True,
            )
            try:
                capture_thread.start()
                LOGGER.info("Camera server started on port %s (detection %s)",
                            PORT, "off" if detector is None else "on")
                while not stop_event.is_set():
                    server.handle_request()
            finally:
                stop_event.set()
                frames.close()
                if capture_thread.ident is not None:
                    capture_thread.join()

            if frames.error is not None:
                return 1

    except KeyboardInterrupt:
        LOGGER.info("Stopping camera server...")
    except Exception:
        LOGGER.exception("Camera server failed")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
