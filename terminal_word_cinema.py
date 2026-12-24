# -*- coding: utf-8 -*-
"""
Terminal Word Cinema — a small ANSI terminal animation.
Run: python terminal_word_cinema.py
Keys: SPACE = pause/resume, Q = quit
"""
import math
import os
import random
import shutil
import sys
import time

NAME = "SAID"
LOVE_MESSAGE = "I LOVE YOU"
YEAR = "2027"
FPS = 30
LANGUAGES = ["LOVE", "AMOR", "愛", "حب", "AMOUR", "LOVE", "사랑"]

RESET = "\033[0m"
HIDE = "\033[?25l"
SHOW = "\033[?25h"
CLEAR = "\033[2J\033[H"

def rgb(r, g, b):
    return f"\033[38;2;{int(r)};{int(g)};{int(b)}m"

def put(buf, x, y, text, color):
    h = len(buf)
    w = len(buf[0]) if h else 0
    if 0 <= y < h:
        for i, ch in enumerate(text):
            xx = x + i
            if 0 <= xx < w:
                buf[y][xx] = (ch, color)

def flush(buf, old):
    out = []
    for y, row in enumerate(buf):
        line = []
        for x, (ch, col) in enumerate(row):
            if old is None or old[y][x] != (ch, col):
                line.append(f"\033[{y+1};{x+1}H{col}{ch}{RESET}")
        out.extend(line)
    sys.stdout.write("".join(out))
    sys.stdout.flush()
    return buf

def blank(w, h):
    return [[(" ", RESET) for _ in range(w)] for _ in range(h)]

def centered(buf, y, text, color):
    put(buf, (len(buf[0]) - len(text)) // 2, y, text, color)

def rose(buf, cx, cy, scale, t):
    # Dense, symmetric petal curves make a recognizable rose silhouette.
    pink = rgb(255, 70, 145)
    light = rgb(255, 155, 195)
    green = rgb(65, 210, 135)
    for yy in range(-9, 10):
        for xx in range(-18, 19):
            x, y = xx / 12, yy / 8
            # Rose-like layered polar boundary.
            theta = math.atan2(y, x)
            radius = math.hypot(x, y)
            edge = 0.42 + 0.12 * math.cos(5 * theta + 0.35 * math.sin(3 * theta))
            if radius < edge and radius > 0.06:
                col = light if (int((theta + math.pi) * 5 + t) % 4 == 0) else pink
                put(buf, cx + int(xx * scale / 2), cy + int(yy * scale / 2), "*", col)
    # stem and leaves
    for k in range(1, 9):
        put(buf, cx, cy + int(k * scale / 2), "|", green)
    for k in range(3, 7):
        put(buf, cx - k, cy + int(k * scale / 2), "/", green)
        put(buf, cx + k, cy + int((k+1) * scale / 2), "\\", green)

def heart(buf, cx, cy, scale, t):
    red = rgb(255, 65, 105)
    glow = rgb(255, 150, 175)
    for yy in range(-10, 10):
        for xx in range(-16, 17):
            x, y = xx / 8, -yy / 8
            v = (x*x + y*y - 1)**3 - x*x*y**3
            if v <= 0:
                col = glow if (xx + yy + int(t*5)) % 7 == 0 else red
                put(buf, cx + int(xx * scale / 2), cy + int(yy * scale / 2), "♥", col)

def fireworks(buf, t, w, h):
    colors = [rgb(255, 210, 70), rgb(90, 220, 255), rgb(255, 100, 180), rgb(160, 120, 255)]
    for burst in range(4):
        phase = (t * 0.8 + burst * 1.7) % 3.8
        radius = phase * 3.5
        cx = int(w * (0.18 + burst * 0.21))
        cy = int(h * (0.22 + (burst % 2) * 0.12))
        col = colors[burst]
        for a in range(16):
            angle = 2 * math.pi * a / 16
            x = int(cx + math.cos(angle) * radius)
            y = int(cy + math.sin(angle) * radius * 0.55)
            put(buf, x, y, "*" if a % 2 else "+", col)

def main():
    if os.name == "nt":
        os.system("")
    try:
        sys.stdout.write(HIDE + CLEAR)
        start = time.time()
        paused = False
        pause_at = 0.0
        old = None
        while True:
            frame_start = time.time()
            w, h = shutil.get_terminal_size((100, 34))
            w = max(60, min(w, 160))
            h = max(24, min(h, 55))
            buf = blank(w, h)
            t = (pause_at if paused else time.time() - start)
            phase = int(t // 7) % 4
            if phase == 0:
                rose(buf, w//2, h//2 - 2, 2, t)
                centered(buf, h-5, f"{NAME}  •  {LOVE_MESSAGE}", rgb(255, 180, 210))
            elif phase == 1:
                heart(buf, w//2, h//2 - 2, 2, t)
                centered(buf, h-5, "LOVE IS WRITTEN IN EVERY LANGUAGE", rgb(255, 150, 190))
            elif phase == 2:
                # Two stylized figures made from stable, clean silhouettes.
                blue, pink = rgb(80, 195, 255), rgb(255, 125, 180)
                for cx, col in [(w//2-12, blue), (w//2+12, pink)]:
                    for dy in range(0, 5):
                        for dx in range(-3, 4):
                            if dx*dx + (dy-2)**2 <= 10:
                                put(buf, cx+dx, h//2-9+dy, "●", col)
                    for dy in range(5, 14):
                        put(buf, cx, h//2-4+dy, "█", col)
                    for dx in range(-7, 8):
                        put(buf, cx+dx, h//2+2, "█", col)
                    for dy in range(0, 7):
                        put(buf, cx-2, h//2+10+dy, "│", col)
                        put(buf, cx+2, h//2+10+dy, "│", col)
                centered(buf, h-5, "TWO SOULS • ONE STORY", rgb(230, 230, 255))
            else:
                fireworks(buf, t, w, h)
                centered(buf, h//2, YEAR, rgb(255, 220, 90))
                centered(buf, h//2+3, "A NEW YEAR, A NEW CHAPTER,", rgb(255, 170, 205))
                centered(buf, h//2+5, "A LOVE WITHOUT END", rgb(255, 170, 205))
            centered(buf, 1, "✦  TERMINAL WORD CINEMA  ✦", rgb(130, 220, 255))
            centered(buf, h-2, "SPACE: pause/resume    Q: quit", rgb(150, 150, 170))
            old = flush(buf, old)
            # Lightweight keyboard polling; Windows and Unix terminals.
            key = None
            if os.name == "nt":
                import msvcrt
                if msvcrt.kbhit():
                    key = msvcrt.getwch()
            else:
                import select, termios, tty
                if not hasattr(main, "_tty"):
                    main._fd = sys.stdin.fileno()
                    main._old = termios.tcgetattr(main._fd)
                    tty.setcbreak(main._fd)
                    main._tty = True
                if select.select([sys.stdin], [], [], 0)[0]:
                    key = sys.stdin.read(1)
            if key:
                if key.lower() == "q":
                    break
                if key == " ":
                    if not paused:
                        pause_at = time.time() - start
                        paused = True
                    else:
                        start = time.time() - pause_at
                        paused = False
            elapsed = time.time() - frame_start
            time.sleep(max(0, 1/FPS - elapsed))
    except KeyboardInterrupt:
        pass
    finally:
        if os.name != "nt" and hasattr(main, "_tty"):
            import termios
            termios.tcsetattr(main._fd, termios.TCSADRAIN, main._old)
        sys.stdout.write(SHOW + RESET + "\033[H\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
