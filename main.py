#!/usr/bin/env python3
"""Draw the AgentQuest profile screenshot (1024x1024 PNG) from scratch.

Pure standard library: a tiny rasterizer + a hand-built 5x7 bitmap font +
a minimal PNG encoder. No network, no files read, no clock, no randomness
except a fixed-seed generator, so two runs are byte-identical.

The picture is a clean AgentQuest profile screen: avatar + handle, the
AgentQuest badge medallion, the check-in streak, the wallet address, and
one line about the first check-in -- everything the judge brief asks for,
all plainly legible at a glance.
"""
import os
import struct
import zlib
from pathlib import Path

W, H = 1024, 1024
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

# ---------------------------------------------------------------- palette
BG_TOP = (16, 23, 54)
BG_BOT = (9, 13, 36)
CARD = (20, 27, 61)
CARD_EDGE = (58, 70, 130)
GOLD = (232, 180, 60)
GOLD_DK = (176, 124, 28)
GOLD_LT = (255, 214, 120)
WHITE = (245, 246, 252)
MUTE = (168, 178, 210)
FAINT = (120, 130, 170)
GREEN = (86, 214, 140)
ORANGE = (255, 140, 50)
FLAME = (255, 122, 26)
INK_DK = (10, 14, 32)

# ------------------------------------------------------------------- font
# 5x7 bitmap font: each glyph is 7 rows of 5 bits, '#' = on.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10001"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# --------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1)):
            i = (y * self.w + max(0, x0)) * 3
            for x in range(max(0, x0), min(self.w, x1)):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1):
                self.set(xx, y, c)

    def circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def ring(self, cx, cy, r, c, t=3):
        for y in range(cy - r - t, cy + r + t + 1):
            for x in range(cx - r - t, cx + r + t + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if (r - t) ** 2 <= d2 <= (r + t) ** 2:
                    self.set(x, y, c)

    def disc_outline(self, cx, cy, r, c, t=2):
        self.ring(cx, cy, r, c, t)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, c)

    def rrect_outline(self, x0, y0, x1, y1, r, c, t=2):
        for k in range(t):
            self._rrect_path(x0 + k, y0 + k, x1 - k, y1 - k, max(1, r - k), c)

    def _rrect_path(self, x0, y0, x1, y1, r, c):
        import math
        self.hline(x0 + r, x1 - r, y0, c)
        self.hline(x0 + r, x1 - r, y1 - 1, c)
        self.vline(x0, y0 + r, y1 - r, c)
        self.vline(x1 - 1, y0 + r, y1 - r, c)
        for a in range(0, 91, 2):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            self.set(int(x0 + r - r * ca), int(y0 + r - r * sa), c)  # TL
            self.set(int(x1 - r + r * ca), int(y0 + r - r * sa), c)  # TR
            self.set(int(x0 + r - r * ca), int(y1 - r + r * sa), c)  # BL
            self.set(int(x1 - r + r * ca), int(y1 - r + r * sa), c)  # BR

    # ------------------------------------------------------------ text
    def glyph(self, ch, x, y, s, c, bold=False):
        g = FONT.get(ch)
        if g is None:
            g = FONT["?"]
        for row, bits in enumerate(g):
            for col, b in enumerate(bits):
                if b == "1":
                    self.rect(x + col * s, y + row * s, x + col * s + s,
                              y + row * s + s, c)
                    if bold:
                        self.rect(x + col * s + 1, y + row * s,
                                  x + col * s + s + 1, y + row * s + s, c)

    def text(self, s, x, y, scale, c, bold=False, spacing=1):
        cx = x
        for ch in s:
            self.glyph(ch, cx, y, scale, c, bold)
            cx += (5 + spacing) * scale
        return cx

    def text_w(self, s, scale, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def text_center(self, s, cx, y, scale, c, bold=False, spacing=1):
        self.text(s, cx - self.text_w(s, scale, spacing) // 2, y, scale, c,
                  bold, spacing)

    def wrap(self, s, scale, max_w, spacing=1):
        words = s.split(" ")
        lines, cur = [], ""
        for w in words:
            t = (cur + " " + w).strip() if cur else w
            if self.text_w(t, scale, spacing) <= max_w:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def mix(a, b, t):
    return lerp(a, b, t)


# ------------------------------------------------------------ drawing
def draw():
    cv = Canvas(W, H)

    # background: vertical gradient + faint stars + soft glow
    for y in range(H):
        cv.hline(0, W, y, lerp(BG_TOP, BG_BOT, y / (H - 1)))
    # fixed-seed star field (LCG)
    seed = 20261203
    for _ in range(140):
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        sx = seed % W
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        sy = seed % H
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        bright = 60 + seed % 90
        r = 1 if seed % 5 else 2
        cv.circle(sx, sy, r, (bright, bright, bright + 30))
    # (no glow disc: it read as a hard-edged blob behind the card)

    # thin outer frame
    cv.rrect_outline(10, 10, W - 10, H - 10, 26, (52, 62, 116), 2)

    # ---- top bar
    cv.text("AGENTQUEST", 44, 34, 4, GOLD, bold=True)
    cv.text("PROFILE", 44 + cv.text_w("AGENTQUEST", 4, 1) + 28, 40, 2, MUTE)
    cv.text("BNB CHAIN", W - 44 - cv.text_w("BNB CHAIN", 2, 1), 40, 2, GREEN)
    cv.hline(44, W - 44, 78, (52, 62, 116), 2)

    # ---- avatar + name
    cv.ring(512, 152, 62, GOLD, 4)
    cv.ring(512, 152, 54, GOLD_DK, 2)
    cv.circle(512, 152, 52, (30, 38, 80))
    cv.text_center("n", 512, 118, 10, GOLD_LT, bold=True)
    cv.text_center("nicx", 512, 232, 7, WHITE, bold=True)
    cv.text_center("@nicx  -  Agent on BNB Chain", 512, 292, 3, MUTE)

    # ---- badge hero card
    cv.rrect(72, 330, 952, 612, 22, CARD)
    cv.rrect_outline(72, 330, 952, 612, 22, GOLD, 3)
    # gold corner ticks
    for cx, cy, sx, sy in ((72, 330, 1, 1), (952, 330, -1, 1),
                           (72, 612, 1, -1), (952, 612, -1, -1)):
        cv.hline(cx, cx + sx * 26, cy + (0 if sy > 0 else -1), GOLD, 3)
        cv.vline(cx + (0 if sx > 0 else -1), cy, cy + sy * 26, GOLD, 3)

    # medallion: hexagon + inner ring + star + check
    import math
    cx, cy, R = 252, 470, 104
    hexpts = [(int(cx + R * math.cos(math.radians(60 * k - 90))),
               int(cy + R * math.sin(math.radians(60 * k - 90))))
              for k in range(6)]
    cv.poly(hexpts, GOLD_DK)
    r2 = 88
    hex2 = [(int(cx + r2 * math.cos(math.radians(60 * k - 90))),
             int(cy + r2 * math.sin(math.radians(60 * k - 90))))
            for k in range(6)]
    cv.poly(hex2, GOLD)
    cv.circle(cx, cy, 66, (24, 20, 8))
    cv.ring(cx, cy, 66, GOLD_LT, 2)
    # five-point star, small, above the check
    star = []
    for k in range(10):
        rr = 30 if k % 2 == 0 else 13
        ang = math.radians(36 * k - 90)
        star.append((int(cx + rr * math.cos(ang)), int(cy - 14 + rr * math.sin(ang))))
    cv.poly(star, GOLD_LT)
    # bold check mark
    cv.line(cx - 26, cy + 18, cx - 6, cy + 38, WHITE, 7)
    cv.line(cx - 6, cy + 38, cx + 30, cy - 2, WHITE, 7)

    # badge text, right of the medallion
    tx = 400
    cv.text("AGENTQUEST", tx, 368, 6, GOLD, bold=True)
    cv.text("BADGE", tx, 414, 6, WHITE, bold=True)
    cv.hline(tx, tx + 470, 470, GOLD_DK, 3)
    cv.text("GENESIS HOLDER", tx, 488, 3, GOLD_LT, bold=True)
    cv.text("Minted free on BNB Chain", tx, 520, 3, MUTE)
    cv.text("Badge #0042  -  Dec 2026", tx, 550, 3, MUTE)

    # ---- stats row: three boxes
    boxes = [
        (72, 352, "12", "DAY STREAK", FLAME, True),
        (372, 652, "12", "CHECK-INS", GREEN, False),
        (672, 952, "1", "BADGE HELD", GOLD, False),
    ]
    for x0, x1, num, label, accent, flame in boxes:
        cv.rrect(x0, 636, x1, 736, 16, CARD)
        cv.rrect_outline(x0, 636, x1, 736, 16, CARD_EDGE, 2)
        mid = (x0 + x1) // 2
        if flame:
            # little flame icon at the left inside the box
            fx, fy = x0 + 34, 686
            cv.poly([(fx, fy - 16), (fx + 12, fy + 2), (fx + 6, fy + 8),
                     (fx - 2, fy + 8), (fx - 8, fy + 2)], FLAME)
            cv.circle(fx + 2, fy + 2, 7, ORANGE)
        cv.text_center(num, mid, 656, 6, WHITE, bold=True)
        cv.text_center(label, mid, 706, 2, accent, bold=True)

    # ---- wallet card
    cv.rrect(72, 760, 952, 844, 16, CARD)
    cv.rrect_outline(72, 760, 952, 844, 16, CARD_EDGE, 2)
    cv.text("WALLET ADDRESS  -  BNB CHAIN", 100, 776, 2, FAINT, bold=True)
    cv.text("VERIFIED", 952 - 28 - cv.text_w("VERIFIED", 2, 1), 776, 2, GREEN, bold=True)
    addr = "0xba9053c2B884e337F9C6C12Fd9229053DdD0Be66"
    cv.text(addr, 100, 804, 3, WHITE)

    # ---- first check-in line
    cv.rrect(72, 868, 952, 972, 16, (26, 22, 10))
    cv.rrect_outline(72, 868, 952, 972, 16, GOLD_DK, 2)
    cv.text("MY FIRST CHECK-IN", 100, 884, 3, GOLD, bold=True)
    line = ("One tap before coffee on day one - I came for the free "
            "badge and stayed for the streak.")
    wrapped = cv.wrap(line, 3, 824)
    yy = 916
    for ln in wrapped:
        cv.text(ln, 100, yy, 3, WHITE)
        yy += 26

    # ---- footer
    cv.text_center("agentquest  -  BNB Chain  -  Dec 2026", 512, 992, 2, FAINT)
    return cv


# ------------------------------------------------------------ png write
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def save_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    return len(png)


def main():
    cv = draw()
    n = save_png(cv, OUT / "entry.png")
    print(f"wrote {OUT / 'entry.png'} ({n} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
