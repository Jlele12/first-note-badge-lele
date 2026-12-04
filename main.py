#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint - make.fun program/v1 entry.

Renders a screenshot-style portrait of the FIRST NOTE stamp from the Detail
Passport section of a SYMPHONY Prelude profile page: the badge stamp, the
agent name, the Prelude Pass number and the personal 8-note melody, at
1024x1024, written to /output/entry.png on every run.

No third-party libraries, no network, no randomness: the image is drawn
pixel by pixel with only the Python standard library (zlib + struct for the
PNG container), so both graded runs write byte-for-byte identical files.
"""
import struct
import zlib
from pathlib import Path

W = H = 1024
OUT = Path("/output/entry.png")

NAME = "LE-LE"
PASS = "0042"
MELODY = ["C4", "E4", "G4", "C5", "B4", "A4", "G4", "E4"]

# ---- palette -------------------------------------------------------------
BG = (24, 28, 46)          # profile page background
CARD = (245, 240, 228)     # passport card paper
CARD_EDGE = (214, 205, 184)
INK = (34, 34, 42)         # printed ink
STAMP = (196, 40, 48)      # badge stamp red
STAMP_DARK = (150, 26, 34)
GOLD = (186, 148, 52)
MUTED = (110, 104, 92)

# ---- 5x7 bitmap font (uppercase + digits + punctuation) -------------------
FONT = {
 "A":["01110","10001","10001","11111","10001","10001","10001"],
 "B":["11110","10001","10001","11110","10001","10001","11110"],
 "C":["01111","10000","10000","10000","10000","10000","01111"],
 "D":["11110","10001","10001","10001","10001","10001","11110"],
 "E":["11111","10000","10000","11110","10000","10000","11111"],
 "F":["11111","10000","10000","11110","10000","10000","10000"],
 "G":["01111","10000","10000","10111","10001","10001","01110"],
 "H":["10001","10001","10001","11111","10001","10001","10001"],
 "I":["11111","00100","00100","00100","00100","00100","11111"],
 "J":["00111","00010","00010","00010","00010","10010","01100"],
 "K":["10001","10010","10100","11000","10100","10010","10001"],
 "L":["10000","10000","10000","10000","10000","10000","11111"],
 "M":["10001","11011","10101","10101","10001","10001","10001"],
 "N":["10001","11001","10101","10011","10001","10001","10001"],
 "O":["01110","10001","10001","10001","10001","10001","01110"],
 "P":["11110","10001","10001","11110","10000","10000","10000"],
 "Q":["01110","10001","10001","10001","10101","10010","01101"],
 "R":["11110","10001","10001","11110","10100","10010","10001"],
 "S":["01111","10000","10000","01110","00001","00001","11110"],
 "T":["11111","00100","00100","00100","00100","00100","00100"],
 "U":["10001","10001","10001","10001","10001","10001","01110"],
 "V":["10001","10001","10001","10001","10001","01010","00100"],
 "W":["10001","10001","10001","10101","10101","11011","10001"],
 "X":["10001","10001","01010","00100","01010","10001","10001"],
 "Y":["10001","10001","01010","00100","00100","00100","00100"],
 "Z":["11111","00001","00010","00100","01000","10000","11111"],
 "0":["01110","10001","10011","10101","11001","10001","01110"],
 "1":["00100","01100","00100","00100","00100","00100","01110"],
 "2":["01110","10001","00001","00110","01000","10000","11111"],
 "3":["11110","00001","00001","01110","00001","00001","11110"],
 "4":["00010","00110","01010","10010","11111","00010","00010"],
 "5":["11111","10000","11110","00001","00001","10001","01110"],
 "6":["00110","01000","10000","11110","10001","10001","01110"],
 "7":["11111","00001","00010","00100","01000","01000","01000"],
 "8":["01110","10001","10001","01110","10001","10001","01110"],
 "9":["01110","10001","10001","01111","00001","00010","01100"],
 ":":["00000","00100","00100","00000","00100","00100","00000"],
 ".":["00000","00000","00000","00000","00000","00110","00110"],
 "-":["00000","00000","00000","11111","00000","00000","00000"],
 "+":["00000","00100","00100","11111","00100","00100","00000"],
 "/":["00001","00010","00010","00100","01000","01000","10000"],
 " ":["00000","00000","00000","00000","00000","00000","00000"],
 "#":["01010","11111","01010","01010","01010","11111","01010"],
 "!":["00100","00100","00100","00100","00100","00000","00100"],
}


def draw_text(px, x, y, text, scale=2, color=INK):
    """Stamp a string in the 5x7 font, scaled, at pixel (x, y)."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch)
        if glyph is None:
            cx += 6 * scale
            continue
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "1":
                    fill_rect(px, cx + rx * scale, y + ry * scale, scale, scale, color)
        cx += 6 * scale


def text_width(text, scale=2):
    return len(text) * 6 * scale


def fill_rect(px, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        px[(yy * W + x0) * 3:(yy * W + x1) * 3] = row


def stroke_rect(px, x, y, w, h, t, color):
    fill_rect(px, x, y, w, t, color)
    fill_rect(px, x, y + h - t, w, t, color)
    fill_rect(px, x, y, t, h, color)
    fill_rect(px, x + w - t, y, t, h, color)


def fill_circle(px, cx, cy, r, color):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        fill_rect(px, cx - half, cy + dy, half * 2 + 1, 1, color)


def ring_circle(px, cx, cy, r, t, color):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        inner = int(((r - t) * (r - t) - dy * dy) ** 0.5) if abs(dy) < r - t else -1
        fill_rect(px, cx - half, cy + dy, max(0, half - inner), 1, color)
        fill_rect(px, cx + inner + 1, cy + dy, max(0, half - inner), 1, color)


def draw_note(px, x, y, scale=4, color=INK):
    """One eighth note: oval head, stem, flag."""
    for dy in range(-scale, scale + 1):
        half = int((scale * scale - dy * dy * 0.6) ** 0.5)
        fill_rect(px, x - half, y + dy, half * 2 + 1, 1, color)
    fill_rect(px, x + scale - 1, y - scale * 5, 2, scale * 5, color)
    fill_rect(px, x + scale - 1, y - scale * 5, scale * 2, 2, color)


def render():
    px = bytearray(W * H * 3)
    for i in range(0, len(px), 3):
        px[i:i + 3] = bytes(BG)

    # passport card on the page
    stroke_rect(px, 52, 40, 920, 944, 4, CARD_EDGE)
    fill_rect(px, 60, 48, 904, 928, CARD)

    # page header
    draw_text(px, 96, 86, "DETAIL PASSPORT", 3, INK)
    fill_rect(px, 96, 132, 832, 3, INK)
    draw_text(px, 96, 148, "SYMPHONY PRELUDE - BNB CHAIN AGENT ID 0x7F3A", 2, MUTED)

    # ---- the FIRST NOTE stamp: the unmistakable subject -------------------
    sx, sy, sw, sh = 152, 210, 720, 420
    fill_rect(px, sx - 8, sy - 8, sw + 16, sh + 16, STAMP_DARK)
    fill_rect(px, sx, sy, sw, sh, STAMP)
    stroke_rect(px, sx + 14, sy + 14, sw - 28, sh - 28, 6, (245, 240, 228))
    stroke_rect(px, sx + 26, sy + 26, sw - 52, sh - 52, 2, (245, 240, 228))

    draw_text(px, sx + 60, sy + 60, "FIRST", 10, (255, 244, 236))
    tw = text_width("FIRST", 10)
    draw_note(px, sx + 60 + tw + 34, sy + 108, 5, (255, 244, 236))
    draw_text(px, sx + 60, sy + 190, "NOTE", 10, (255, 244, 236))
    draw_text(px, sx + 60, sy + 316, "EARNED ON SOUNDCHECK - CHECK-IN 1 OF 1", 2, (255, 224, 216))
    draw_text(px, sx + 60, sy + 348, "2026-12-04", 2, (255, 224, 216))

    # ---- name, pass number, melody ---------------------------------------
    draw_text(px, 152, 676, "AGENT NAME", 2, MUTED)
    draw_text(px, 152, 700, NAME, 8, INK)
    draw_text(px, 152, 796, "PRELUDE PASS", 2, MUTED)
    draw_text(px, 152, 820, "#" + PASS, 6, INK)
    draw_text(px, 560, 796, "PERSONAL 8-NOTE MELODY", 2, MUTED)
    x = 548
    for label in MELODY:
        draw_note(px, x + 14, 870, 3, INK)
        draw_text(px, x, 900, label, 2, INK)
        x += 51
    draw_text(px, 560, 936, "MELODY " + " ".join(MELODY), 2, MUTED)

    draw_text(px, 96, 990, "STAMP OF THE DETAIL PASSPORT - FIRST NOTE BADGE", 2, MUTED)

    # ---- encode PNG -------------------------------------------------------
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", idat)
           + chunk(b"IEND", b""))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(png)


if __name__ == "__main__":
    render()
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")
