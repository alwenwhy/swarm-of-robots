import cv2

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Condition, Event, Thread
from time import sleep

from camera.capture import Camera


HOST = "0.0.0.0"
PORT = 8000

JPEG_QUALITY = 80
FRAME_WAIT_TIMEOUT = 5
CAPTURE_THREAD_JOIN_TIMEOUT = 2

class FrameBuffer:

    def __init__(self):
        self.condition = Condition()
        self.frame = None
        self.sequence = 0

    def publish(self, frame):
        with self.condition:
            self.frame = frame
            self.sequence += 1
            self.condition.notify_all()

    def get_latest(self):
        with self.condition:
            return self.frame

    def wait_for_next(self, last_sequence):
        with self.condition:
            self.condition.wait_for(
                lambda: self.sequence > last_sequence,
                timeout=FRAME_WAIT_TIMEOUT
            )

            if self.sequence <= last_sequence:
                return None, last_sequence

            return self.frame, self.sequence

class StreamHandler(BaseHTTPRequestHandler):

    frames = None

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

def capture_loop(camera, frames, stop_event):

    while not stop_event.is_set():

        success, frame = camera.read()

        if not success:
            sleep(0.02)
            continue

        success, encoded = cv2.imencode(
            ".jpg",
            frame,
            [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
        )

        if success:
            frames.publish(encoded.tobytes())

def main():

    camera = Camera()
    frames = FrameBuffer()
    stop_event = Event()

    StreamHandler.frames = frames

    server = ThreadingHTTPServer(
        (HOST, PORT),
        StreamHandler
    )

    capture_thread = Thread(
        target=capture_loop,
        args=(camera, frames, stop_event),
        daemon=True
    )

    try:
        camera.open()

        capture_thread.start()

        print(f"Camera server started on port {PORT}")

        server.serve_forever()

    except KeyboardInterrupt:
        print("\nStopping camera server...")

    finally:
        stop_event.set()

        server.server_close()

        if capture_thread.is_alive():
            capture_thread.join(timeout=CAPTURE_THREAD_JOIN_TIMEOUT)

        camera.release()


if __name__ == "__main__":
    main()
