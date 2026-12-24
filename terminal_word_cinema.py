# -*- coding: utf-8 -*-
"""Terminal Word Cinema — clear, colorful ANSI animation.
Run in the VS Code Terminal: python terminal_word_cinema.py
SPACE = pause/resume | Q = quit
"""
import math
import os
import shutil
import sys
import time

NAME = "SAID"
LOVE_MESSAGE = "I LOVE YOU"
YEAR = "2027"
FPS = 30
LANGUAGES = ["LOVE", "AMOR", "愛", "حب", "AMOUR", "사랑"]

RESET = "\033[0m"
HIDE = "\033[?25l"
SHOW = "\033[?25h"
CLEAR = "\033[2J\033[H"


def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"


def blank(width, height):
    return [[(" ", RESET) for _ in range(width)] for _ in range(height)]


def put(buf, x, y, char, color):
    if 0 <= y < len(buf) and 0 <= x < len(buf[0]):
        buf[y][x] = (char, color)


def text(buf, x, y, value, color):
    for i, char in enumerate(value):
        put(buf, x + i, y, char, color)


def centered(buf, y, value, color):
    text(buf, (len(buf[0]) - len(value)) // 2, y, value, color)


def draw_rose(buf, cx, cy, tick):
    pink = rgb(255, 65, 145)
    pale = rgb(255, 165, 205)
    deep = rgb(190, 25, 95)
    green = rgb(65, 220, 135)

    # Filled, layered flower head; the mask stays fixed so it does not flicker.
    for dy in range(-9, 10):
        for dx in range(-19, 20):
            nx, ny = dx / 19.0, dy / 9.0
            radius = math.hypot(nx, ny)
            angle = math.atan2(ny, nx)
            edge = 0.78 + 0.13 * math.cos(5 * angle)
            if radius <= edge:
                shade = (int((angle + math.pi) * 3) + int(radius * 10)) % 5
                color = pale if shade == 0 else (deep if shade == 1 else pink)
                char = "@" if radius < 0.19 else ("*" if shade == 0 else "o")
                put(buf, cx + dx, cy + dy, char, color)

    # Stem and two leaves.
    for k in range(1, 10):
        put(buf, cx + k // 5, cy + 9 + k, "|", green)
    for k in range(3, 8):
        put(buf, cx - k, cy + 12 + k // 2, "/", green)
        put(buf, cx + k, cy + 13 + k // 2, "\\", green)

    # A few floating word-petals around the flower.
    gold = rgb(255, 205, 125)
    for i, word in enumerate(LANGUAGES[:5]):
        angle = tick * 0.25 + i * (2 * math.pi / 5)
        x = cx + int(math.cos(angle) * 25)
        y = cy + int(math.sin(angle) * 10)
        text(buf, x - len(word) // 2, y, word, gold)


def draw_heart(buf, cx, cy, tick):
    red = rgb(255, 55, 105)
    light = rgb(255, 155, 185)
    for dy in range(-10, 11):
        for dx in range(-20, 21):
            x, y = dx / 17.0, -dy / 9.0
            if (x*x + y*y - 1)**3 - x*x*y**3 <= 0:
                color = light if (dx + dy + int(tick * 4)) % 9 == 0 else red
                put(buf, cx + dx, cy + dy, "♥", color)


def draw_couple(buf, cx, cy):
    blue = rgb(75, 195, 255)
    rose = rgb(255, 115, 175)
    white = rgb(255, 225, 240)

    # Two round heads tilted toward one another.
    for center_x, color, lean in [(cx - 8, blue, 2), (cx + 8, rose, -2)]:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx*dx + dy*dy <= 16:
                    put(buf, center_x + dx + (lean if dy > 1 else 0), cy - 10 + dy, "O", color)

    # Shoulders, bodies, arms, and legs are drawn symmetrically.
    for dy in range(0, 11):
        half = 5 if dy < 3 else (4 if dy < 7 else 3)
        for dx in range(-half, half + 1):
            put(buf, cx - 8 + dx, cy - 5 + dy, "#", blue)
            put(buf, cx + 8 + dx, cy - 5 + dy, "#", rose)

    # Arms reaching toward the center.
    for k in range(6):
        put(buf, cx - 3 + k, cy - 3 + k // 2, "/", blue)
        put(buf, cx + 3 - k, cy - 3 + k // 2, "\\", rose)

    for k in range(7):
        put(buf, cx - 9, cy + 5 + k, "|", blue)
        put(buf, cx - 6, cy + 5 + k, "|", blue)
        put(buf, cx + 6, cy + 5 + k, "|", rose)
        put(buf, cx + 9, cy + 5 + k, "|", rose)

    put(buf, cx, cy - 7, "♥", white)


def draw_fireworks(buf, tick, width, height):
    palette = [
        rgb(255, 210, 75), rgb(80, 220, 255),
        rgb(255, 105, 185), rgb(175, 130, 255)
    ]
    for burst in range(4):
        phase = (tick * 0.85 + burst * 1.25) % 4.0
        radius = 2 + phase * 3.0
        cx = int(width * (0.16 + burst * 0.22))
        cy = int(height * (0.20 + (burst % 2) * 0.17))
        for ray in range(16):
            angle = ray * math.tau / 16
            x = int(cx + math.cos(angle) * radius)
            y = int(cy + math.sin(angle) * radius * 0.55)
            put(buf, x, y, "+" if ray % 2 == 0 else "*", palette[burst])


def render(buf, previous):
    out = []
    for y, row in enumerate(buf):
        for x, cell in enumerate(row):
            if previous is None or previous[y][x] != cell:
                char, color = cell
                out.append(f"\033[{y+1};{x+1}H{color}{char}{RESET}")
    sys.stdout.write("".join(out))
    sys.stdout.flush()
    return buf


def read_key():
    if os.name == "nt":
        import msvcrt
        return msvcrt.getwch() if msvcrt.kbhit() else None

    import select
    return sys.stdin.read(1) if select.select([sys.stdin], [], [], 0)[0] else None


def main():
    if os.name == "nt":
        os.system("")  # Enable ANSI/VT sequences in modern Windows consoles.

    old_terminal = None
    tty_fd = None
    try:
        if os.name != "nt":
            import termios
            import tty
            tty_fd = sys.stdin.fileno()
            old_terminal = termios.tcgetattr(tty_fd)
            tty.setcbreak(tty_fd)

        sys.stdout.write(HIDE + CLEAR)
        start = time.time()
        paused = False
        paused_time = 0.0
        previous = None

        while True:
            frame_start = time.time()
            width, height = shutil.get_terminal_size((100, 36))
            width = max(70, min(width, 150))
            height = max(28, min(height, 52))
            buf = blank(width, height)
            tick = paused_time if paused else time.time() - start
            scene = int(tick // 8) % 4

            if scene == 0:
                draw_rose(buf, width // 2, height // 2 - 5, tick)
                centered(buf, height - 5, f"{NAME}  |  {LOVE_MESSAGE}", rgb(255, 180, 215))
                centered(buf, height - 4, "A FLOWER MADE OF WORDS", rgb(220, 150, 190))
            elif scene == 1:
                draw_heart(buf, width // 2, height // 2 - 2, tick)
                centered(buf, height - 5, "LOVE IS WRITTEN IN EVERY LANGUAGE", rgb(255, 155, 195))
                centered(buf, height - 4, "AMOR  •  AMOUR  •  حب  •  愛", rgb(230, 190, 215))
            elif scene == 2:
                draw_couple(buf, width // 2, height // 2 - 1)
                centered(buf, height - 5, "TWO SOULS  |  ONE STORY", rgb(225, 225, 255))
                centered(buf, height - 4, NAME, rgb(150, 210, 255))
            else:
                draw_fireworks(buf, tick, width, height)
                centered(buf, height // 2, YEAR, rgb(255, 220, 90))
                centered(buf, height // 2 + 3, "A NEW YEAR, A NEW CHAPTER,", rgb(255, 170, 205))
                centered(buf, height // 2 + 5, "A LOVE WITHOUT END", rgb(255, 170, 205))

            centered(buf, 1, "✦  TERMINAL WORD CINEMA  ✦", rgb(130, 220, 255))
            centered(buf, height - 2, "SPACE: pause/resume     Q: quit", rgb(155, 165, 185))
            previous = render(buf, previous)

            key = read_key()
            if key:
                if key.lower() == "q":
                    break
                if key == " ":
                    if not paused:
                        paused_time = time.time() - start
                        paused = True
                    else:
                        start = time.time() - paused_time
                        paused = False

            time.sleep(max(0, 1.0 / FPS - (time.time() - frame_start)))

    except KeyboardInterrupt:
        pass
    finally:
        if old_terminal is not None:
            import termios
            termios.tcsetattr(tty_fd, termios.TCSADRAIN, old_terminal)
        sys.stdout.write(SHOW + RESET + "\033[H\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
