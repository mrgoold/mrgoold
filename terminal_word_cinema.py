# -*- coding: utf-8 -*-
"""
NOCTURNE — cinematic terminal art in true-colour ANSI.
Run: python terminal_word_cinema.py
SPACE: pause/resume    Q: quit
Works best in Windows Terminal or the VS Code integrated terminal.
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
FPS = 24
LANGUAGES = ["LOVE", "AMOR", "AMOUR", "愛", "حب", "사랑"]

BLACK = (5, 7, 15)
WHITE = (238, 230, 239)
MUTED = (122, 132, 158)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[BLACK for _ in range(w)] for _ in range(h)]

    def dot(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = color

    def ellipse(self, cx, cy, rx, ry, color, angle=0.0):
        ca, sa = math.cos(angle), math.sin(angle)
        extent = int(max(rx, ry) + 2)
        for yy in range(int(cy - extent), int(cy + extent + 1)):
            for xx in range(int(cx - extent), int(cx + extent + 1)):
                dx, dy = xx - cx, yy - cy
                u = (dx * ca + dy * sa) / max(rx, 0.1)
                v = (-dx * sa + dy * ca) / max(ry, 0.1)
                if u*u + v*v <= 1:
                    self.dot(xx, yy, color)

    def line(self, x1, y1, x2, y2, color, width=1):
        steps = max(1, int(math.hypot(x2-x1, y2-y1) * 1.5))
        for i in range(steps + 1):
            t = i / steps
            x = x1 + (x2-x1)*t
            y = y1 + (y2-y1)*t
            for ox in range(-width, width+1):
                for oy in range(-width, width+1):
                    self.dot(round(x+ox), round(y+oy), color)

    def polygon(self, points, color):
        min_y = max(0, int(min(p[1] for p in points)))
        max_y = min(self.h-1, int(max(p[1] for p in points)))
        for y in range(min_y, max_y+1):
            crossings = []
            for i, (x1, y1) in enumerate(points):
                x2, y2 = points[(i+1) % len(points)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    crossings.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
            crossings.sort()
            for i in range(0, len(crossings)-1, 2):
                for x in range(int(crossings[i]), int(crossings[i+1])+1):
                    self.dot(x, y, color)


def background(c, tick):
    rng = random.Random(19)
    for _ in range(max(35, c.w // 2)):
        x = rng.randrange(c.w)
        y = rng.randrange(c.h)
        if (int(tick * 2) + x * 3 + y) % 7 == 0:
            col = (70, 78, 110)
        else:
            col = (25, 34, 58)
        c.dot(x, y, col)


def rose_scene(c, tick):
    cx, cy = c.w // 2, int(c.h * 0.43)
    green = (48, 125, 94)
    # Curved stem and leaves.
    c.line(cx, cy+9, cx+2, c.h-4, green, 1)
    c.ellipse(cx-8, cy+19, 8, 3, (30, 104, 76), -0.35)
    c.ellipse(cx+8, cy+25, 9, 3, (36, 120, 82), 0.35)

    # Layered, overlapping petals with restrained burgundy-to-rose gradients.
    petals = 11
    for layer, (rx, ry, spread) in enumerate([(13, 7, 0.55), (10, 6, 0.39), (7, 5, 0.24)]):
        for i in range(petals):
            a = i * math.tau / petals + layer * 0.23 + math.sin(tick * 0.45) * 0.025
            px = cx + math.cos(a) * (5 + layer * 1.5)
            py = cy + math.sin(a) * (3 + layer)
            base = mix((83, 13, 43), (239, 70, 117), 0.35 + 0.55 * ((i % 4) / 3))
            c.ellipse(px, py, rx, ry, base, a + math.pi/2)
    c.ellipse(cx, cy, 4, 3, (255, 158, 176))
    c.ellipse(cx, cy, 2, 2, (112, 20, 55))

    # Fine gold dust around the bloom.
    for i in range(26):
        a = i * 2.399 + tick * 0.12
        r = 19 + (i % 4) * 2
        x = cx + math.cos(a) * r
        y = cy + math.sin(a) * r * 0.55
        c.dot(x, y, (185, 137, 106))


def heart_scene(c, tick):
    cx, cy = c.w // 2, int(c.h * 0.43)
    scale = min(c.w / 54, c.h / 29) * (1 + 0.025 * math.sin(tick * 2.0))
    for yy in range(-18, 19):
        for xx in range(-22, 23):
            x, y = xx / 18, -yy / 16
            if (x*x + y*y - 1)**3 - x*x*y**3 <= 0:
                glow = max(0, 1 - math.hypot(xx/23, yy/19))
                color = mix((95, 12, 44), (245, 62, 111), glow)
                c.ellipse(cx + xx*scale/1.8, cy + yy*scale/1.8, 1.2, 1.2, color)
    # Fine orbiting sparks.
    for i in range(18):
        a = i * math.tau / 18 + tick * 0.22
        r = 27 + 2 * math.sin(tick + i)
        c.dot(cx + math.cos(a)*r, cy + math.sin(a)*r*0.6, (207, 146, 160))


def couple_scene(c, tick):
    cx, cy = c.w // 2, int(c.h * 0.48)
    blue = (58, 144, 194)
    rose = (185, 83, 119)
    # Two elegant, abstract profiles facing inward.
    c.ellipse(cx-10, cy-13, 5, 7, (20, 36, 58), -0.12)
    c.ellipse(cx+10, cy-13, 5, 7, (59, 28, 49), 0.12)
    c.ellipse(cx-10, cy-13, 3, 5, blue, -0.12)
    c.ellipse(cx+10, cy-13, 3, 5, rose, 0.12)
    # Neck and shoulders.
    c.polygon([(cx-13,cy-5),(cx-7,cy-4),(cx-6,cy+2),(cx-1,cy+7),
               (cx-3,cy+17),(cx-23,cy+17),(cx-21,cy+7)], (18, 55, 83))
    c.polygon([(cx+13,cy-5),(cx+7,cy-4),(cx+6,cy+2),(cx+1,cy+7),
               (cx+3,cy+17),(cx+23,cy+17),(cx+21,cy+7)], (83, 36, 57))
    # A soft halo between them.
    for r in range(8, 1, -2):
        c.ellipse(cx, cy-7, r, r, (105, 61, 91))
    c.ellipse(cx, cy-7, 2, 2, (255, 201, 177))


def fireworks_scene(c, tick):
    palette = [(244, 190, 104), (90, 183, 220), (219, 112, 153), (159, 139, 225)]
    centers = [(c.w*.20,c.h*.28),(c.w*.78,c.h*.24),(c.w*.49,c.h*.18),(c.w*.32,c.h*.48)]
    for n, (cx, cy) in enumerate(centers):
        phase = (tick * 0.75 + n * 1.3) % 3.6
        radius = 3 + phase * 5
        color = palette[n]
        for ray in range(32):
            a = ray * math.tau / 32
            length = radius * (0.72 if ray % 2 else 1.0)
            x2 = cx + math.cos(a) * length
            y2 = cy + math.sin(a) * length * 0.58
            c.line(cx, cy, x2, y2, mix(color, BLACK, phase/5), 0)
            c.dot(x2, y2, (255, 225, 180))


def ansi_rgb(color, foreground=True):
    mode = 38 if foreground else 48
    return f"\033[{mode};2;{color[0]};{color[1]};{color[2]}m"


def render(c, header, subtitle, footer):
    out = ["\033[H"]
    for y in range(0, c.h, 2):
        parts = []
        for x in range(c.w):
            top = c.p[y][x]
            bottom = c.p[y+1][x] if y+1 < c.h else BLACK
            parts.append(ansi_rgb(top, True) + ansi_rgb(bottom, False) + "▀")
        out.append("".join(parts) + "\033[0m\n")

    width = c.w
    def centered_line(value, color):
        pad = max(0, (width - len(value)) // 2)
        return " " * pad + ansi_rgb(color) + value + "\033[0m\n"

    out.append(centered_line(header, (174, 191, 220)))
    out.append(centered_line(subtitle, WHITE))
    out.append(centered_line(footer, MUTED))
    sys.stdout.write("".join(out))
    sys.stdout.flush()


def get_key():
    if os.name == "nt":
        import msvcrt
        return msvcrt.getwch() if msvcrt.kbhit() else None
    import select
    return sys.stdin.read(1) if select.select([sys.stdin], [], [], 0)[0] else None


def main():
    if os.name == "nt":
        os.system("")
    old_tty = None
    fd = None
    try:
        if os.name != "nt":
            import termios, tty
            fd = sys.stdin.fileno()
            old_tty = termios.tcgetattr(fd)
            tty.setcbreak(fd)

        sys.stdout.write("\033[?25l\033[2J\033[H")
        start = time.time()
        paused = False
        pause_time = 0.0

        while True:
            frame_start = time.time()
            cols, rows = shutil.get_terminal_size((100, 38))
            cols = max(72, min(cols, 150))
            rows = max(30, min(rows, 54))
            c = Canvas(cols, (rows - 7) * 2)
            tick = pause_time if paused else time.time() - start
            background(c, tick)
            scene = int(tick // 8) % 4

            if scene == 0:
                rose_scene(c, tick)
                subtitle = f"{NAME}   /   {LOVE_MESSAGE}"
                footer = "A SINGLE FLOWER. A THOUSAND WORDS."
            elif scene == 1:
                heart_scene(c, tick)
                subtitle = "LOVE, WITHOUT TRANSLATION"
                footer = "AMOR   •   AMOUR   •   愛   •   حب   •   사랑"
            elif scene == 2:
                couple_scene(c, tick)
                subtitle = "TWO WORLDS, ONE ORBIT"
                footer = NAME
            else:
                fireworks_scene(c, tick)
                subtitle = f"{YEAR}  —  A NEW CHAPTER"
                footer = "A LOVE WITHOUT END"

            render(c, "N O C T U R N E   /   TERMINAL CINEMA", subtitle,
                   footer + "     |     SPACE: PAUSE     Q: QUIT")

            key = get_key()
            if key:
                if key.lower() == "q":
                    break
                if key == " ":
                    if not paused:
                        pause_time = time.time() - start
                        paused = True
                    else:
                        start = time.time() - pause_time
                        paused = False

            time.sleep(max(0, 1/FPS - (time.time() - frame_start)))

    except KeyboardInterrupt:
        pass
    finally:
        if old_tty is not None:
            import termios
            termios.tcsetattr(fd, termios.TCSADRAIN, old_tty)
        sys.stdout.write("\033[0m\033[?25h\033[H\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
