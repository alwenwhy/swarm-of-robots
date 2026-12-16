import argparse

import pygame
import requests


def drive(session, url):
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
            clock.tick(100)
    finally:
        send("STOP")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host", help="IP Raspberry Pi")
    args = parser.parse_args()
    pygame.display.set_mode((360, 80))
    pygame.display.set_caption("W/S — левая гусеница   ↑/↓ — правая")
    try:
        with requests.Session() as session:
            session.trust_env = False
            drive(session, f"http://{args.host}:8000/api/cmd")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
