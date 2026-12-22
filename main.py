#!/usr/bin/env python3
"""
main.py - Generate 1024x1024 PNG of a cat working the night shift at a convenience store.
Pure stdlib only: zlib, struct, math. No PIL, no external deps.
Deterministic, no network, no random, no time.
"""

import zlib
import struct
import math
import os
import sys

# ─── Constants ──────────────────────────────────────────────────────────────
WIDTH = 1024
HEIGHT = 1024
MAX_BYTES = 1_048_576  # 1 MiB

# Color palette (RGBA, 0-255)
COLORS = {
    # Background / store
    'floor': (0x2A, 0x2A, 0x35, 255),
    'wall': (0x3D, 0x3D, 0x4A, 255),
    'shelf_bg': (0x25, 0x25, 0x30, 255),
    'shelf_front': (0x35, 0x35, 0x42, 255),
    'fluorescent': (0xE8, 0xE8, 0xD0, 255),
    'fluorescent_dim': (0xA0, 0xA0, 0x88, 255),

    # Counter
    'counter_top': (0x4A, 0x45, 0x40, 255),
    'counter_front': (0x3A, 0x36, 0x32, 255),
    'counter_side': (0x30, 0x2D, 0x2A, 255),
    'register_body': (0x20, 0x20, 0x28, 255),
    'register_screen': (0x10, 0x30, 0x10, 255),
    'register_keys': (0x40, 0x40, 0x48, 255),
    'scanner_base': (0x18, 0x18, 0x20, 255),
    'scanner_glass': (0x00, 0x40, 0x60, 255),
    'scanner_beam': (0xFF, 0x20, 0x20, 255),
    'scanner_glow': (0xFF, 0x60, 0x60, 180),

    # Cat (black cat = dark charcoal)
    'cat_fur': (0x1A, 0x1A, 0x22, 255),
    'cat_fur_light': (0x2A, 0x2A, 0x35, 255),
    'cat_eye_white': (0xF0, 0xF0, 0xE8, 255),
    'cat_eye_iris': (0xFF, 0xD0, 0x40, 255),
    'cat_eye_pupil': (0x00, 0x00, 0x00, 255),
    'cat_nose': (0xFF, 0x80, 0xA0, 255),
    'cat_paw_pad': (0xFF, 0xA0, 0xC0, 255),
    'cat_whisker': (0xE0, 0xE0, 0xE0, 255),

    # Visor cap
    'visor_green': (0x20, 0x80, 0x30, 255),
    'visor_dark': (0x10, 0x50, 0x18, 255),
    'visor_brim': (0x08, 0x38, 0x10, 255),

    # Name tag
    'tag_bg': (0xFF, 0xF0, 0xC0, 255),
    'tag_border': (0xC0, 0x90, 0x30, 255),
    'tag_clip': (0xB0, 0xB0, 0xC0, 255),

    # Banana
    'banana_yellow': (0xFF, 0xD0, 0x20, 255),
    'banana_tip': (0xC0, 0x80, 0x10, 255),
    'banana_shade': (0xE0, 0xB0, 0x18, 255),

    # Sleepy gray customer
    'cust_fur': (0x70, 0x68, 0x68, 255),
    'cust_fur_light': (0x90, 0x88, 0x88, 255),
    'cust_eye': (0x10, 0x10, 0x10, 255),
    'cust_nose': (0x40, 0x30, 0x30, 255),
    'cust_ear': (0x50, 0x48, 0x48, 255),

    # Snacks on shelves
    'snack_red': (0xC0, 0x30, 0x30, 255),
    'snack_blue': (0x30, 0x50, 0xC0, 255),
    'snack_green': (0x30, 0xA0, 0x40, 255),
    'snack_orange': (0xE0, 0x80, 0x20, 255),
    'snack_purple': (0x90, 0x40, 0xC0, 255),
    'snack_yellow': (0xE0, 0xC0, 0x20, 255),
    'snack_white': (0xE8, 0xE8, 0xE0, 255),

    # Clock
    'clock_face': (0xF0, 0xF0, 0xE8, 255),
    'clock_rim': (0x30, 0x30, 0x38, 255),
    'clock_hand': (0x10, 0x10, 0x10, 255),
    'clock_center': (0x10, 0x10, 0x10, 255),
    'clock_numbers': (0x10, 0x10, 0x10, 255),
}

# ─── PNG Writer (stdlib only) ───────────────────────────────────────────────

def write_png(filename, pixels, width, height):
    """Write RGBA pixels to PNG file. pixels = list of rows, each row = list of (r,g,b,a)."""
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0
        row = pixels[y]
        for x in range(width):
            r, g, b, a = row[x]
            raw.extend([r, g, b, a])

    compressed = zlib.compress(raw, level=9)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', compressed)
    png += chunk(b'IEND', b'')

    with open(filename, 'wb') as f:
        f.write(png)

    return len(png)

# ─── Drawing Primitives ─────────────────────────────────────────────────────

def create_canvas(w, h, bg_color):
    return [[bg_color[:] for _ in range(w)] for _ in range(h)]

def blend_pixel(canvas, x, y, color):
    if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
        return
    src_r, src_g, src_b, src_a = color
    if src_a == 255:
        canvas[y][x] = color
        return
    dst_r, dst_g, dst_b, dst_a = canvas[y][x]
    a = src_a / 255.0
    canvas[y][x] = (
        int(dst_r * (1 - a) + src_r * a),
        int(dst_g * (1 - a) + src_g * a),
        int(dst_b * (1 - a) + src_b * a),
        255
    )

def draw_line(canvas, x0, y0, x1, y1, color, thickness=1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for tx in range(-thickness//2, thickness//2 + 1):
            for ty in range(-thickness//2, thickness//2 + 1):
                blend_pixel(canvas, x0 + tx, y0 + ty, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy

def draw_circle(canvas, cx, cy, r, color, filled=True):
    if filled:
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r*r - dy*dy)))
            for x in range(cx - dx, cx + dx + 1):
                blend_pixel(canvas, x, cy + dy, color)
    else:
        x = r
        y = 0
        err = 0
        while x >= y:
            for px, py in [(x, y), (y, x), (-y, x), (-x, y), (-x, -y), (-y, -x), (y, -x), (x, -y)]:
                blend_pixel(canvas, cx + px, cy + py, color)
            y += 1
            err += 1 + 2*y
            if 2*(err - x) + 1 > 0:
                x -= 1
                err += 1 - 2*x

def draw_ellipse(canvas, cx, cy, rx, ry, color, filled=True):
    if filled:
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0, 1 - (dy*dy)/(ry*ry))))
            for x in range(cx - dx, cx + dx + 1):
                blend_pixel(canvas, x, cy + dy, color)
    else:
        for angle in range(0, 360, 2):
            rad = math.radians(angle)
            x = int(cx + rx * math.cos(rad))
            y = int(cy + ry * math.sin(rad))
            blend_pixel(canvas, x, y, color)

def draw_rect(canvas, x, y, w, h, color, filled=True):
    if filled:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                blend_pixel(canvas, xx, yy, color)
    else:
        for xx in range(x, x + w):
            blend_pixel(canvas, xx, y, color)
            blend_pixel(canvas, xx, y + h - 1, color)
        for yy in range(y, y + h):
            blend_pixel(canvas, x, yy, color)
            blend_pixel(canvas, x + w - 1, yy, color)

def draw_triangle(canvas, x1, y1, x2, y2, x3, y3, color):
    pts = sorted([(x1, y1), (x2, y2), (x3, y3)], key=lambda p: p[1])
    (x1, y1), (x2, y2), (x3, y3) = pts
    def interpolate(y, xa, ya, xb, yb):
        if ya == yb:
            return xa
        return xa + (xb - xa) * (y - ya) / (yb - ya)
    if y2 == y3:
        for y in range(y1, y3 + 1):
            if y < y2:
                xl = interpolate(y, x1, y1, x2, y2)
                xr = interpolate(y, x1, y1, x3, y3)
            else:
                xl = interpolate(y, x2, y2, x3, y3)
                xr = interpolate(y, x1, y1, x3, y3)
            for x in range(int(math.ceil(xl)), int(math.floor(xr)) + 1):
                blend_pixel(canvas, x, y, color)
    elif y1 == y2:
        for y in range(y1, y3 + 1):
            xl = interpolate(y, x1, y1, x3, y3)
            xr = interpolate(y, x2, y2, x3, y3)
            for x in range(int(math.ceil(xl)), int(math.floor(xr)) + 1):
                blend_pixel(canvas, x, y, color)
    else:
        x4 = interpolate(y2, x1, y1, x3, y3)
        for y in range(y1, y2):
            xl = interpolate(y, x1, y1, x2, y2)
            xr = interpolate(y, x1, y1, x3, y3)
            for x in range(int(math.ceil(xl)), int(math.floor(xr)) + 1):
                blend_pixel(canvas, x, y, color)
        for y in range(y2, y3 + 1):
            xl = interpolate(y, x2, y2, x3, y3)
            xr = interpolate(y, x4, y2, x3, y3)
            for x in range(int(math.ceil(xl)), int(math.floor(xr)) + 1):
                blend_pixel(canvas, x, y, color)

def draw_polygon(canvas, points, color):
    if len(points) < 3:
        return
    min_y = min(p[1] for p in points)
    max_y = max(p[1] for p in points)
    for y in range(min_y, max_y + 1):
        intersections = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                if y1 != y2:
                    x = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
                    intersections.append(x)
        intersections.sort()
        for i in range(0, len(intersections), 2):
            if i + 1 < len(intersections):
                xl = int(math.ceil(intersections[i]))
                xr = int(math.floor(intersections[i + 1]))
                for x in range(xl, xr + 1):
                    blend_pixel(canvas, x, y, color)

# ─── Scene Drawing ──────────────────────────────────────────────────────────

def draw_background(canvas):
    wall_h = int(HEIGHT * 0.6)
    draw_rect(canvas, 0, 0, WIDTH, wall_h, COLORS['wall'])
    draw_rect(canvas, 0, wall_h, WIDTH, HEIGHT - wall_h, COLORS['floor'])
    for i in range(3):
        fx = 150 + i * 300
        fy = 40
        fw = 220
        fh = 25
        draw_rect(canvas, fx, fy, fw, fh, COLORS['fluorescent'])
        draw_rect(canvas, fx + 5, fy + 5, fw - 10, fh - 10, COLORS['fluorescent_dim'])

def draw_shelves(canvas):
    shelf_y_start = 60
    shelf_h = 110
    shelf_count = 4
    shelf_gap = 15
    for s in range(shelf_count):
        y = shelf_y_start + s * (shelf_h + shelf_gap)
        draw_rect(canvas, 80, y, WIDTH - 160, shelf_h, COLORS['shelf_bg'])
        draw_rect(canvas, 80, y, WIDTH - 160, 4, COLORS['shelf_front'])
        snack_colors = [
            COLORS['snack_red'], COLORS['snack_blue'], COLORS['snack_green'],
            COLORS['snack_orange'], COLORS['snack_purple'], COLORS['snack_yellow'], COLORS['snack_white']
        ]
        for i in range(12):
            sx = 100 + i * 70 + (s * 17) % 30
            sy = y + 10 + (s * 23) % 20
            sw = 35 + (i * 7) % 25
            sh = 50 + (i * 11) % 30
            color = snack_colors[(i + s * 3) % len(snack_colors)]
            draw_rect(canvas, sx, sy, sw, sh, color)
            draw_rect(canvas, sx, sy, sw, 3, tuple(min(c + 30, 255) for c in color[:3]) + (255,))

def draw_clock(canvas):
    cx = WIDTH - 120
    cy = 100
    r = 50
    draw_circle(canvas, cx, cy, r, COLORS['clock_face'])
    draw_circle(canvas, cx, cy, r, COLORS['clock_rim'], filled=False)
    draw_circle(canvas, cx, cy, r - 1, COLORS['clock_rim'], filled=False)
    for num, angle_deg in [(12, -90), (3, 0), (6, 90), (9, 180)]:
        rad = math.radians(angle_deg)
        nx = int(cx + (r - 12) * math.cos(rad))
        ny = int(cy + (r - 12) * math.sin(rad))
        if num == 12:
            draw_rect(canvas, nx - 6, ny - 8, 12, 10, COLORS['clock_numbers'])
        elif num == 3:
            draw_rect(canvas, nx - 4, ny - 6, 8, 12, COLORS['clock_numbers'])
        elif num == 6:
            draw_rect(canvas, nx - 6, ny, 12, 10, COLORS['clock_numbers'])
        elif num == 9:
            draw_rect(canvas, nx - 4, ny - 6, 8, 12, COLORS['clock_numbers'])
    hx = int(cx + (r * 0.5) * math.cos(0))
    hy = int(cy + (r * 0.5) * math.sin(0))
    draw_line(canvas, cx, cy, hx, hy, COLORS['clock_hand'], thickness=5)
    mx = int(cx + (r * 0.8) * math.cos(math.radians(-90)))
    my = int(cy + (r * 0.8) * math.sin(math.radians(-90)))
    draw_line(canvas, cx, cy, mx, my, COLORS['clock_hand'], thickness=3)
    draw_circle(canvas, cx, cy, 4, COLORS['clock_center'])

def draw_counter(canvas):
    top_y = 620
    points_top = [
        (80, top_y),
        (WIDTH - 80, top_y),
        (WIDTH - 40, top_y + 50),
        (40, top_y + 50),
    ]
    draw_polygon(canvas, points_top, COLORS['counter_top'])
    points_front = [
        (40, top_y + 50),
        (WIDTH - 40, top_y + 50),
        (WIDTH - 20, HEIGHT - 20),
        (20, HEIGHT - 20),
    ]
    draw_polygon(canvas, points_front, COLORS['counter_front'])
    points_side = [
        (20, HEIGHT - 20),
        (40, top_y + 50),
        (80, top_y),
        (60, HEIGHT),
    ]
    draw_polygon(canvas, points_side, COLORS['counter_side'])

    # Register/till on left side of counter
    reg_x = 160
    reg_y = top_y - 90
    reg_w = 130
    reg_h = 100
    draw_rect(canvas, reg_x, reg_y, reg_w, reg_h, COLORS['register_body'])
    draw_rect(canvas, reg_x + 10, reg_y + 8, reg_w - 20, 35, COLORS['register_screen'])
    for ky in range(3):
        for kx in range(4):
            draw_rect(canvas, reg_x + 15 + kx * 24, reg_y + 50 + ky * 14, 18, 12, COLORS['register_keys'])

    # Scanner on counter top, centered for cat paw
    scan_x = 460
    scan_y = top_y - 55
    scan_w = 100
    scan_h = 55
    draw_rect(canvas, scan_x, scan_y, scan_w, scan_h, COLORS['scanner_base'])
    draw_rect(canvas, scan_x + 10, scan_y + 8, scan_w - 20, scan_h - 20, COLORS['scanner_glass'])
    beam_y = scan_y + scan_h // 2
    draw_line(canvas, scan_x + 15, beam_y, scan_x + scan_w - 15, beam_y, COLORS['scanner_beam'], thickness=4)
    for gy in range(beam_y - 3, beam_y + 4):
        draw_line(canvas, scan_x + 15, gy, scan_x + scan_w - 15, gy, COLORS['scanner_glow'], thickness=1)

    return {
        'top_y': top_y,
        'scan_x': scan_x,
        'scan_y': scan_y,
        'scan_w': scan_w,
        'scan_h': scan_h,
        'beam_y': beam_y,
        'reg_x': reg_x,
        'reg_y': reg_y,
    }

def draw_cat(canvas, counter_info):
    top_y = counter_info['top_y']
    scan_x = counter_info['scan_x']
    beam_y = counter_info['beam_y']

    # Cat centered behind counter, larger, paw on scanner
    cat_cx = WIDTH // 2
    cat_cy = top_y - 140

    # Body (torso) - larger
    body_w = 180
    body_h = 200
    body_x = cat_cx - body_w // 2
    body_y = cat_cy + 50
    draw_rect(canvas, body_x, body_y, body_w, body_h, COLORS['cat_fur'])
    draw_circle(canvas, body_x, body_y, 25, COLORS['cat_fur'])
    draw_circle(canvas, body_x + body_w, body_y, 25, COLORS['cat_fur'])
    draw_circle(canvas, body_x, body_y + body_h, 30, COLORS['cat_fur'])
    draw_circle(canvas, body_x + body_w, body_y + body_h, 30, COLORS['cat_fur'])
    draw_ellipse(canvas, cat_cx, body_y + 40, 50, 30, COLORS['cat_fur_light'])

    # Head - larger
    head_r = 85
    draw_circle(canvas, cat_cx, cat_cy, head_r, COLORS['cat_fur'])
    draw_circle(canvas, cat_cx - 60, cat_cy + 20, 30, COLORS['cat_fur'])
    draw_circle(canvas, cat_cx + 60, cat_cy + 20, 30, COLORS['cat_fur'])
    draw_circle(canvas, cat_cx, cat_cy + 55, 35, COLORS['cat_fur_light'])

    # Ears
    ear_h = 55
    draw_triangle(canvas,
        cat_cx - 55, cat_cy - 60,
        cat_cx - 30, cat_cy - 60 - ear_h,
        cat_cx - 5, cat_cy - 60,
        COLORS['cat_fur'])
    draw_triangle(canvas,
        cat_cx + 5, cat_cy - 60,
        cat_cx + 30, cat_cy - 60 - ear_h,
        cat_cx + 55, cat_cy - 60,
        COLORS['cat_fur'])
    draw_triangle(canvas,
        cat_cx - 50, cat_cy - 55,
        cat_cx - 30, cat_cy - 55 - ear_h + 12,
        cat_cx - 10, cat_cy - 55,
        (0xFF, 0xA0, 0xB0, 255))
    draw_triangle(canvas,
        cat_cx + 10, cat_cy - 55,
        cat_cx + 30, cat_cy - 55 - ear_h + 12,
        cat_cx + 50, cat_cy - 55,
        (0xFF, 0xA0, 0xB0, 255))

    # Eyes - tired professional squint
    eye_y = cat_cy - 15
    eye_w = 32
    eye_h = 16
    # Left eye
    draw_ellipse(canvas, cat_cx - 35, eye_y, eye_w, eye_h, COLORS['cat_eye_white'])
    draw_ellipse(canvas, cat_cx - 35, eye_y, 14, 12, COLORS['cat_eye_iris'])
    draw_ellipse(canvas, cat_cx - 35, eye_y, 5, 10, COLORS['cat_eye_pupil'])
    draw_ellipse(canvas, cat_cx - 35, eye_y - 8, eye_w + 6, 10, COLORS['cat_fur'])
    # Right eye
    draw_ellipse(canvas, cat_cx + 35, eye_y, eye_w, eye_h, COLORS['cat_eye_white'])
    draw_ellipse(canvas, cat_cx + 35, eye_y, 14, 12, COLORS['cat_eye_iris'])
    draw_ellipse(canvas, cat_cx + 35, eye_y, 5, 10, COLORS['cat_eye_pupil'])
    draw_ellipse(canvas, cat_cx + 35, eye_y - 8, eye_w + 6, 10, COLORS['cat_fur'])

    # Nose
    draw_ellipse(canvas, cat_cx, cat_cy + 22, 10, 8, COLORS['cat_nose'])
    # Mouth
    draw_line(canvas, cat_cx, cat_cy + 30, cat_cx, cat_cy + 40, COLORS['cat_fur'], thickness=3)
    draw_line(canvas, cat_cx - 12, cat_cy + 40, cat_cx + 12, cat_cy + 40, COLORS['cat_fur'], thickness=3)

    # Whiskers
    for wx in range(3):
        dy = wx * 6 - 6
        draw_line(canvas, cat_cx - 55, cat_cy + 25 + dy, cat_cx - 85, cat_cy + 22 + dy, COLORS['cat_whisker'], thickness=1)
        draw_line(canvas, cat_cx + 55, cat_cy + 25 + dy, cat_cx + 85, cat_cy + 22 + dy, COLORS['cat_whisker'], thickness=1)

    # VISOR CAP - green, centered
    visor_cx = cat_cx
    visor_cy = cat_cy - 80
    visor_w = 130
    draw_ellipse(canvas, visor_cx, visor_cy - 18, visor_w // 2, 26, COLORS['visor_green'])
    draw_ellipse(canvas, visor_cx, visor_cy - 18, visor_w // 2 - 5, 22, COLORS['visor_dark'])
    draw_ellipse(canvas, visor_cx, visor_cy + 2, visor_w // 2 + 10, visor_w // 10, COLORS['visor_brim'])
    draw_ellipse(canvas, visor_cx, visor_cy + 2, visor_w // 2 + 6, visor_w // 12, COLORS['visor_dark'])
    draw_ellipse(canvas, visor_cx, visor_cy - 24, visor_w // 2 - 10, 8, (0x40, 0xA0, 0x50, 255))

    # NAME TAG on chest (shape only, no text)
    tag_x = cat_cx - 30
    tag_y = body_y + 20
    tag_w = 60
    tag_h = 40
    draw_rect(canvas, tag_x, tag_y, tag_w, tag_h, COLORS['tag_bg'])
    draw_rect(canvas, tag_x, tag_y, tag_w, tag_h, COLORS['tag_border'], filled=False)
    draw_rect(canvas, tag_x + 1, tag_y + 1, tag_w - 2, tag_h - 2, COLORS['tag_border'], filled=False)
    draw_rect(canvas, cat_cx - 5, tag_y - 10, 10, 12, COLORS['tag_clip'])
    draw_rect(canvas, tag_x + 10, tag_y + 8, 40, 5, COLORS['tag_border'])
    draw_rect(canvas, tag_x + 10, tag_y + 17, 32, 4, COLORS['tag_border'])
    draw_rect(canvas, tag_x + 10, tag_y + 25, 24, 4, COLORS['tag_border'])

    # LEFT ARM & PAW on scanner - clear connection
    shoulder_x = cat_cx - body_w // 2
    shoulder_y = body_y + 40
    paw_x = scan_x + counter_info['scan_w'] // 2
    paw_y = beam_y + 8
    # Upper arm
    draw_line(canvas, shoulder_x, shoulder_y, cat_cx - 20, top_y - 30, COLORS['cat_fur'], thickness=36)
    # Forearm
    draw_line(canvas, cat_cx - 20, top_y - 30, paw_x - 15, paw_y - 5, COLORS['cat_fur'], thickness=32)
    # Paw (large, clearly on scanner)
    draw_ellipse(canvas, paw_x, paw_y, 38, 28, COLORS['cat_fur'])
    for px in range(4):
        pad_x = paw_x - 22 + px * 15
        pad_y = paw_y + 8
        draw_ellipse(canvas, pad_x, pad_y, 8, 6, COLORS['cat_paw_pad'])
    draw_ellipse(canvas, paw_x, paw_y + 14, 18, 10, COLORS['cat_paw_pad'])

    # RIGHT ARM (resting on counter)
    r_shoulder_x = cat_cx + body_w // 2
    r_shoulder_y = body_y + 40
    r_elbow_x = r_shoulder_x + 50
    r_elbow_y = top_y + 10
    r_paw_x = r_elbow_x + 25
    r_paw_y = top_y + 25
    draw_line(canvas, r_shoulder_x, r_shoulder_y, r_elbow_x, r_elbow_y, COLORS['cat_fur'], thickness=34)
    draw_line(canvas, r_elbow_x, r_elbow_y, r_paw_x, r_paw_y, COLORS['cat_fur'], thickness=28)
    draw_ellipse(canvas, r_paw_x, r_paw_y, 30, 22, COLORS['cat_fur'])
    for px in range(3):
        draw_ellipse(canvas, r_paw_x - 12 + px * 12, r_paw_y + 8, 6, 5, COLORS['cat_paw_pad'])

    # Tail
    tail_points = [
        (cat_cx + 90, body_y + body_h - 25),
        (cat_cx + 125, body_y + body_h - 50),
        (cat_cx + 135, body_y + body_h - 85),
        (cat_cx + 125, body_y + body_h - 120),
        (cat_cx + 100, body_y + body_h - 135),
    ]
    for i in range(len(tail_points) - 1):
        draw_line(canvas, tail_points[i][0], tail_points[i][1],
                  tail_points[i+1][0], tail_points[i+1][1], COLORS['cat_fur'], thickness=24)
    draw_circle(canvas, tail_points[-1][0], tail_points[-1][1], 14, COLORS['cat_fur'])

    return {
        'paw_x': paw_x,
        'paw_y': paw_y,
    }

def draw_banana(canvas, cat_info, counter_info):
    scan_x = counter_info['scan_x']
    beam_y = counter_info['beam_y']
    banana_cx = scan_x + counter_info['scan_w'] // 2
    banana_cy = beam_y - 8

    draw_ellipse(canvas, banana_cx, banana_cy, 60, 20, COLORS['banana_yellow'])
    draw_ellipse(canvas, banana_cx + 45, banana_cy - 12, 40, 18, COLORS['banana_yellow'])
    draw_ellipse(canvas, banana_cx + 75, banana_cy - 22, 22, 14, COLORS['banana_tip'])
    draw_ellipse(canvas, banana_cx, banana_cy + 4, 55, 12, COLORS['banana_shade'])
    draw_ellipse(canvas, banana_cx + 45, banana_cy - 8, 35, 10, COLORS['banana_shade'])
    draw_ellipse(canvas, banana_cx + 75, banana_cy - 24, 10, 6, (0xFF, 0xF0, 0x80, 255))
    draw_ellipse(canvas, banana_cx - 60, banana_cy, 10, 18, COLORS['banana_tip'])
    draw_ellipse(canvas, banana_cx + 92, banana_cy - 26, 12, 12, COLORS['banana_tip'])

def draw_customer(canvas, counter_info):
    top_y = counter_info['top_y']
    cx = WIDTH - 180
    cy = top_y - 120

    body_w = 120
    body_h = 150
    body_x = cx - body_w // 2
    body_y = cy + 40
    draw_rect(canvas, body_x, body_y, body_w, body_h, COLORS['cust_fur'])
    draw_circle(canvas, body_x, body_y, 22, COLORS['cust_fur'])
    draw_circle(canvas, body_x + body_w, body_y, 22, COLORS['cust_fur'])
    draw_ellipse(canvas, cx, body_y + 50, 40, 35, COLORS['cust_fur_light'])

    head_r = 65
    draw_circle(canvas, cx, cy, head_r, COLORS['cust_fur'])
    draw_ellipse(canvas, cx - 25, cy - 8, 25, 32, (0x30, 0x28, 0x28, 255))
    draw_ellipse(canvas, cx + 25, cy - 8, 25, 32, (0x30, 0x28, 0x28, 255))
    draw_ellipse(canvas, cx - 25, cy - 22, 22, 14, COLORS['cust_fur_light'])
    draw_ellipse(canvas, cx + 25, cy - 22, 22, 14, COLORS['cust_fur_light'])

    draw_triangle(canvas, cx - 40, cy - 45, cx - 28, cy - 75, cx - 16, cy - 45, COLORS['cust_fur'])
    draw_triangle(canvas, cx + 16, cy - 45, cx + 28, cy - 75, cx + 40, cy - 45, COLORS['cust_fur'])
    draw_triangle(canvas, cx - 36, cy - 42, cx - 28, cy - 67, cx - 20, cy - 42, COLORS['cust_ear'])
    draw_triangle(canvas, cx + 20, cy - 42, cx + 28, cy - 67, cx + 36, cy - 42, COLORS['cust_ear'])

    # Sleepy eyes - half closed slits
    eye_y = cy - 10
    draw_ellipse(canvas, cx - 25, eye_y, 18, 7, COLORS['cust_fur_light'])
    draw_line(canvas, cx - 34, eye_y, cx - 16, eye_y, COLORS['cust_eye'], thickness=4)
    draw_ellipse(canvas, cx + 25, eye_y, 18, 7, COLORS['cust_fur_light'])
    draw_line(canvas, cx + 16, eye_y, cx + 34, eye_y, COLORS['cust_eye'], thickness=4)

    draw_ellipse(canvas, cx, cy + 16, 10, 6, COLORS['cust_nose'])
    draw_ellipse(canvas, cx, cy + 28, 14, 8, (0x30, 0x28, 0x28, 255))

    # Left arm holding coffee cup
    draw_line(canvas, body_x, body_y + 25, cx - 80, top_y + 5, COLORS['cust_fur'], thickness=24)
    cup_x = cx - 80
    cup_y = top_y - 20
    draw_rect(canvas, cup_x - 14, cup_y - 40, 28, 42, (0x50, 0x30, 0x20, 255))
    draw_rect(canvas, cup_x - 16, cup_y - 44, 32, 6, (0x30, 0x20, 0x15, 255))
    draw_line(canvas, cup_x - 6, cup_y - 44, cup_x - 6, cup_y - 60, (0xD0, 0xD0, 0xD0, 180), thickness=2)
    draw_line(canvas, cup_x + 6, cup_y - 44, cup_x + 6, cup_y - 62, (0xD0, 0xD0, 0xD0, 180), thickness=2)
    draw_line(canvas, cup_x, cup_y - 44, cup_x, cup_y - 65, (0xD0, 0xD0, 0xD0, 180), thickness=2)

    # Right arm on counter
    draw_line(canvas, body_x + body_w, body_y + 25, cx + 60, top_y + 15, COLORS['cust_fur'], thickness=24)
    draw_ellipse(canvas, cx + 60, top_y + 22, 24, 16, COLORS['cust_fur'])

    tail_x = cx + 70
    tail_y = body_y + body_h - 35
    for i in range(6):
        ty = tail_y + i * 18
        color = (0x30, 0x28, 0x28, 255) if i % 2 == 0 else COLORS['cust_fur']
        draw_ellipse(canvas, tail_x, ty, 20 - i * 2, 12, color)

def draw_foreground_details(canvas, counter_info):
    reg_x = counter_info['reg_x']
    reg_y = counter_info['reg_y']
    draw_rect(canvas, reg_x + 140, reg_y - 90, 45, 70, (0xF0, 0xF0, 0xE8, 255))
    draw_rect(canvas, reg_x + 145, reg_y - 20, 35, 140, (0xF8, 0xF8, 0xF0, 255))
    for i in range(10):
        draw_line(canvas, reg_x + 148, reg_y - 15 + i * 14, reg_x + 172, reg_y - 15 + i * 14,
                  (0x80, 0x80, 0x80, 100), thickness=1)

def build_scene():
    canvas = create_canvas(WIDTH, HEIGHT, COLORS['wall'])
    draw_background(canvas)
    draw_shelves(canvas)
    draw_clock(canvas)
    counter_info = draw_counter(canvas)
    cat_info = draw_cat(canvas, counter_info)
    draw_banana(canvas, cat_info, counter_info)
    draw_customer(canvas, counter_info)
    draw_foreground_details(canvas, counter_info)
    return canvas

# ─── Main ───────────────────────────────────────────────────────────────────

def main():
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'entry.png')

    print(f"Rendering 1024x1024 scene...", file=sys.stderr)
    canvas = build_scene()

    print(f"Writing PNG to {output_path}...", file=sys.stderr)
    size = write_png(output_path, canvas, WIDTH, HEIGHT)

    print(f"Done. File size: {size} bytes ({size/1024:.1f} KiB)", file=sys.stderr)

    if size > MAX_BYTES:
        print(f"WARNING: File exceeds 1 MiB limit ({MAX_BYTES} bytes)!", file=sys.stderr)
        sys.exit(1)

    with open(output_path, 'rb') as f:
        header = f.read(24)
        if header[:8] != b'\x89PNG\r\n\x1a\n':
            print("ERROR: Invalid PNG signature", file=sys.stderr)
            sys.exit(1)
        ihdr_len = struct.unpack('>I', header[8:12])[0]
        ihdr_data = header[16:16+ihdr_len]
        w, h = struct.unpack('>II', ihdr_data[:8])
        print(f"Verified PNG: {w}x{h}", file=sys.stderr)
        if w != WIDTH or h != HEIGHT:
            print(f"ERROR: Dimensions mismatch: got {w}x{h}, expected {WIDTH}x{HEIGHT}", file=sys.stderr)
            sys.exit(1)

    print("SUCCESS: Valid 1024x1024 PNG under 1 MiB", file=sys.stderr)

if __name__ == '__main__':
    main()