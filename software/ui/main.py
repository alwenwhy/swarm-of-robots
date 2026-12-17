import argparse
from collections import deque
from http.client import HTTPConnection, HTTPException, parse_headers
from io import BytesIO
from threading import Event, Thread

import pygame
import requests


def read_video(host, frames, stopped):
    connection = HTTPConnection(host, 8000, timeout=2)
    while not stopped.is_set():
        try:
            connection.request("GET", "/stream.mjpg")
            with connection.getresponse() as response:
                if response.status == 200:
                    while not stopped.is_set() and response.readline() == b"--FRAME\r\n":
                        size = int(parse_headers(response).get("Content-Length", 0))
                        if not 0 < size <= 4 * 1024 * 1024:
                            break
                        jpeg = response.read(size)
                        if len(jpeg) != size:
                            break
                        frames.append(jpeg)
                        response.readline()
        except (OSError, HTTPException, ValueError):
            pass
        finally:
            connection.close()
        frames.append(None)
        stopped.wait(0.5)


def show_frame(screen, jpeg, waiting):
    if jpeg is None:
        screen.fill("black")
        screen.blit(waiting, waiting.get_rect(center=screen.get_rect().center))
    else:
        try:
            frame = pygame.image.load(BytesIO(jpeg), "frame.jpg")
        except pygame.error:
            return
        screen.blit(pygame.transform.scale(frame, screen.get_size()), (0, 0))
    pygame.display.flip()


def drive(session, url, screen, frames):
    held = set()

    def send(command):
        try:
            response = session.post(url, data=command, timeout=0.2, allow_redirects=False)
            if response.status_code == 200 and response.content == b"OK":
                return True
            print("Ошибка управления:", response.status_code, response.reason)
        except requests.RequestException as exc:
            print(exc)
        return False

    def stop():
        held.clear()
        send("STOP")
        pygame.event.clear(pygame.KEYDOWN)
        return (0, 0)

    repeat_at = 0
    focused = True
    clock = pygame.time.Clock()
    waiting = pygame.font.Font(None, 32).render("Ожидание видео…", True, "white")
    show_frame(screen, None, waiting)
    try:
        last = stop()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.WINDOWFOCUSLOST:
                    focused = False
                    last = stop()
                elif event.type == pygame.WINDOWFOCUSGAINED:
                    focused = True
                elif event.type == pygame.KEYDOWN and focused and not getattr(event, "repeat", False):
                    held.add(event.key)
                elif event.type == pygame.KEYUP:
                    held.discard(event.key)

            left = int(pygame.K_w in held) - int(pygame.K_s in held)
            right = int(pygame.K_UP in held) - int(pygame.K_DOWN in held)
            now = pygame.time.get_ticks()
            if (left, right) != last or ((left or right) and now >= repeat_at):
                if send(f"M {left} {right}"):
                    last = (left, right)
                    repeat_at = now + 100
                else:
                    last = stop()
            if frames:
                show_frame(screen, frames.pop(), waiting)
            clock.tick(100)
    finally:
        send("STOP")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host", help="IP Raspberry Pi")
    args = parser.parse_args()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("W/S — левая гусеница   ↑/↓ — правая")
    pygame.font.init()
    frames = deque(maxlen=1)
    stopped = Event()
    try:
        Thread(target=read_video, args=(args.host, frames, stopped), daemon=True).start()
        with requests.Session() as session:
            session.trust_env = False
            drive(session, f"http://{args.host}:8000/api/cmd", screen, frames)
    finally:
        stopped.set()
        pygame.quit()


if __name__ == "__main__":
    main()
