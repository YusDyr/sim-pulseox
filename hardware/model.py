"""sim-pulseox enclosure: Python port of enclosure.scad (manifold3d CSG).

Renders previews with matplotlib, checks parts for collisions, exports STL.
No OpenSCAD needed:

    uv run --no-project --with manifold3d --with matplotlib --with numpy \
        python hardware/model.py [--variant NAME|all] [check] [render] [stl]

Variants (board x display) are listed in VARIANTS; the default is all of them.
Each one writes renders/overview-<variant>.png and stl/<variant>/*.stl.

Keep the parameters in sync with enclosure.scad.
Axes: X along the finger (0 = finger entry), Y across, Z up.
"""
import math
import sys
from pathlib import Path

import numpy as np
from manifold3d import Manifold

SEG = 48
EPS = 0.01

# ---------------------------------------------------------------- shell
L, W, R = 64, 36, 6
wall, top_t, plate_t = 1.6, 1.6, 1.6
Ht, Hb, gap, clr = 16, 13, 1.0, 0.2
inner_y = W / 2 - wall

# ---------------------------------------------------------------- hinge
hx, hz_plate = 57, -3.5
hz = Hb + gap + hz_plate
max_open = 30
pin_d, knuckle_w, knuckle_r, spring_slot = 2.0, 14, 3, 5
ear_t, ear_r, ear_clr = 3, 2.75, 0.3

# ---------------------------------------------------------------- finger chamber
groove_r, groove_z, groove_end, cavity_x = 11.5, 13.7, 52, 53.5
pad_t, top_pad_t, top_pad_groove = 1.5, 3.0, 2.5

# ---------------------------------------------------------------- components (MEASURE)
# Boards and displays differ per variant: use(<variant>) copies their parameters into the globals below.
BOARDS = {
    # SuperMini nRF52840 (nice!nano v2 clone): over the LiPo and the MAX30102, mid-mount USB-C to the hinge end (+X)
    "supermini": dict(mcu=(33.0, 18.0, 1.0), mcu_pos=(28.6, -9.0), mcu_z=6.8, usb_side="end"),
    # Seeed XIAO (nRF52840 / nRF52840 Plus / ESP32-S3 Plus, all 21x17.8): rotated, top-mount USB-C to the right wall (+Y);
    # room under the board for wires on the back pads
    "xiao": dict(mcu=(17.8, 21, 1.0), mcu_pos=(38, -4.9), mcu_z=5.2, usb_side="side"),
}
DISPLAYS = {
    # 0.96" OLED SSD1306 SPI module: PCB from typical listings, panel and active area from UG-2864HSWEG01
    "oled": dict(disp_pcb=(27.3, 27.8, 1.2), disp_panel=(26.7, 19.26, 1.45), disp_active=(21.744, 10.864)),
    # 0.96" IPS ST7735S 80x160 module (lcdwiki MSP0961: PCB 30x24.04, active 21.70x10.80)
    "tft": dict(disp_pcb=(30, 24.04, 1.6), disp_panel=(24, 13.5, 1.5), disp_active=(21.7, 10.8)),
}
VARIANTS = {   # name: (board, display, description)
    "supermini-oled": ("supermini", "oled", "SuperMini nRF52840 + OLED SSD1306 (main)"),
    "xiao-oled": ("xiao", "oled", "XIAO nRF52840 + OLED SSD1306 (fallback)"),
    "xiao-tft": ("xiao", "tft", "XIAO nRF52840 Plus / ESP32-S3 Plus + IPS TFT ST7735S"),
}
DEFAULT_VARIANT = "supermini-oled"


def use(variant):
    board, disp, _ = VARIANTS[variant]
    g = globals()
    g.update(BOARDS[board], **DISPLAYS[disp], variant=variant)
    # mid-mount USB-C sits centred on the PCB; top-mount sits on it
    g["usb_zc"] = mcu_z + (mcu[2] / 2 if usb_side == "end" else mcu[2] + 1.6)


disp_c = (30, 0)
win_t = 0.8
batt = (30, 20, 5)
batt_pos = (7.5, -15.5)
usb_w, usb_h = 9.5, 3.8
max_pcb = (13, 14, 1.0)
max_c = (44.5, 0)
max_win = (8, 6)
buz_d, buz_h, buz_c = 9, 5.5, (20, 11.8)
btn_c = (9.5, 0)
btn_tact_h, cap_flange_h = 4.3, 0.8
btn_shelf_z = Ht - top_t - cap_flange_h - btn_tact_h
sw_x = 12
boss_pos = [(4.5, 13), (4.5, -13), (59, 12), (59, -12)]
boss_d, screw_pilot, screw_clear = 5, 1.7, 2.3


use(DEFAULT_VARIANT)


# ================================================================ helpers
def cube(x, y, z, sx, sy, sz):
    return Manifold.cube((sx, sy, sz)).translate((x, y, z))


def cyl(h, r, r2=-1.0):
    return Manifold.cylinder(h, r, r2, SEG)


def ycyl(d, h, center=True):
    c = cyl(h, d / 2).rotate((-90, 0, 0))
    return c.translate((0, -h / 2, 0)) if center else c


def xcyl(r, h, r2=-1.0):
    return cyl(h, r, r2).rotate((0, 90, 0))


def rbox(l, w, h, r):
    pts = [cyl(h, r).translate((x, y, 0)) for x in (r, l - r) for y in (-w / 2 + r, w / 2 - r)]
    return Manifold.batch_hull(pts)


# ================================================================ top cover
def top_walls():
    m = rbox(L, W, Ht, R) - rbox(L - 2 * wall, W - 2 * wall, Ht - top_t + EPS, R - wall).translate((wall, 0, -EPS))
    # relief behind the hinge so the cover walls clear the bottom walls at max_open
    c = (Hb - hz) / math.cos(math.radians(max_open))
    wedge = cube(0, -W, -50, 40, 2 * W, 50).rotate((0, -max_open, 0)).translate((hx, 0, hz - (Hb + gap) + c))
    return m - wedge


def top_cover():
    m = top_walls()
    for x, y in boss_pos:
        m += cyl(Ht - top_t - plate_t + EPS, boss_d / 2).translate((x, y, plate_t))
    for y0 in (4, -5.2):  # rails for the button perfboard
        m += cube(wall - EPS, y0, btn_shelf_z, 14 - wall, 1.2, Ht - top_t - btn_shelf_z + EPS)
    cut = [cyl(Ht - top_t - plate_t - 0.6, screw_pilot / 2).translate((x, y, plate_t - EPS)) for x, y in boss_pos]
    aw = (disp_active[0] + 0.6, disp_active[1] + 0.6)
    cut.append(cube(disp_c[0] - aw[0] / 2, disp_c[1] - aw[1] / 2, Ht - top_t - EPS, aw[0], aw[1], top_t + 2 * EPS))
    rw = (disp_active[0] + 4, disp_active[1] + 4)
    cut.append(cube(disp_c[0] - rw[0] / 2, disp_c[1] - rw[1] / 2, Ht - win_t, rw[0], rw[1], win_t + EPS))
    cut.append(cyl(top_t + 2 * EPS, 2.7).translate((btn_c[0], btn_c[1], Ht - top_t - EPS)))
    if usb_side == "end":  # USB-C through the end wall behind the hinge
        uy = mcu_pos[1] + mcu[1] / 2
        cut.append(cube(L - wall - EPS, uy - usb_w / 2, usb_zc - usb_h / 2, wall + 2 * EPS, usb_w, usb_h))
        cut.append(cube(L - 1.0, uy - 6.25, usb_zc - 3.5, 1.0 + EPS, 12.5, 7))
    else:                  # USB-C through the right side wall
        ux = mcu_pos[0] + mcu[0] / 2
        cut.append(cube(ux - usb_w / 2, inner_y - EPS, usb_zc - usb_h / 2, usb_w, wall + 2 * EPS, usb_h))
        cut.append(cube(ux - 6.25, W / 2 - 1.0, usb_zc - 3.5, 12.5, 1.0 + EPS, 7))
    cut.append(cube(sw_x - 2, inner_y - EPS, plate_t, 4, wall + 2 * EPS, 2))
    for dx in (-2.5, 0, 2.5):
        cut.append(ycyl(1.5, wall + 2 * EPS, center=False).translate((buz_c[0] + dx, inner_y - EPS, plate_t + buz_h / 2)))
    for i in range(4):
        cut.append(cube(hx + 0.5 + i * 1.8, -W / 2, Ht - 0.4, 0.9, W, 1))
    for c in cut:
        m -= c
    return m


# ================================================================ top plate
def knuckle():
    body = Manifold.batch_hull([
        cube(hx - knuckle_r, -knuckle_w / 2, -EPS, 2 * knuckle_r, knuckle_w, 0.5),
        ycyl(2 * knuckle_r, knuckle_w).translate((hx, 0, hz_plate)),
    ])
    body -= ycyl(pin_d + 0.3, knuckle_w + 2 * EPS).translate((hx, 0, hz_plate))
    body -= cube(hx - knuckle_r - EPS, -spring_slot / 2, hz_plate - knuckle_r - EPS,
                 2 * knuckle_r + 2 * EPS, spring_slot, knuckle_r - hz_plate + EPS)
    return body


def top_plate():
    m = rbox(L - 2 * (wall + clr), W - 2 * (wall + clr), plate_t, R - wall - clr).translate((wall + clr, 0, 0))
    m += knuckle()
    for x, y in boss_pos:
        m -= cyl(plate_t + 2 * EPS, screw_clear / 2).translate((x, y, -EPS))
        m -= cyl(1.2, 2.0, screw_clear / 2).translate((x, y, -EPS))
    m -= cube(max_c[0] - max_win[0] / 2, max_c[1] - max_win[1] / 2, -EPS, max_win[0], max_win[1], plate_t + 2 * EPS)
    m -= cube(max_c[0] - (max_pcb[0] + 0.4) / 2, max_c[1] - (max_pcb[1] + 0.4) / 2, plate_t - 0.6,
              max_pcb[0] + 0.4, max_pcb[1] + 0.4, 1)
    return m


def pad_top():
    m = cube(2, -11, -top_pad_t, groove_end - 3.5, 22, top_pad_t)
    m -= xcyl(10, L).translate((-1, 0, -top_pad_t - (10 - top_pad_groove)))
    # stay inside the bottom liner's free space
    m ^= xcyl(groove_r - pad_t - 0.3, L).translate((0, 0, groove_z - (Hb + gap)))
    m -= cube(max_c[0] - max_win[0] / 2, max_c[1] - max_win[1] / 2, -top_pad_t - EPS, max_win[0], max_win[1], top_pad_t + 2 * EPS)
    return m


# ================================================================ bottom shell
def ear(s):
    y0 = knuckle_w / 2 + ear_clr if s > 0 else -(knuckle_w / 2 + ear_clr + ear_t)
    return Manifold.batch_hull([
        cube(hx - ear_r, y0, wall - EPS, 2 * ear_r, ear_t, EPS),
        ycyl(2 * ear_r, ear_t, center=False).translate((hx, y0, hz)),
    ])


def bottom_shell():
    m = rbox(L, W, Hb, R)
    m -= rbox(L - 2 * wall, W - 2 * wall, Hb, R - wall).translate((wall, 0, wall)) ^ cube(cavity_x, -W / 2, 0, L, W, Hb + 1)
    m -= cube(hx + 2, -inner_y, 10, L, 2 * inner_y, Hb)   # the plate swings down here
    m += ear(1) + ear(-1)
    m -= xcyl(groove_r, groove_end + EPS).translate((-EPS, 0, groove_z))
    m -= xcyl(groove_r + 3, 3, groove_r).translate((-EPS, 0, groove_z))
    m -= ycyl(pin_d - 0.05, W + 2 * EPS).translate((hx, 0, hz))
    return m


def pad_bottom():
    tube = xcyl(groove_r - 0.15, groove_end - 1).translate((0.5, 0, groove_z)) - xcyl(groove_r - pad_t, L).translate((0, 0, groove_z))
    return tube ^ cube(0, -W / 2, 0, L, W, Hb - 0.3)


def button_cap():
    return cyl(cap_flange_h, 3.75) + cyl(cap_flange_h + top_t + 0.5, 2.5)


def pin():
    return ycyl(pin_d, 35).translate((hx, 0, hz))


# ================================================================ ghost components (top frame)
def mcu_parts():
    if usb_side == "end":  # SuperMini: board with a cut-out for the mid-mount USB-C
        uy = mcu_pos[1] + mcu[1] / 2
        return {
            "MCU board": cube(mcu_pos[0], mcu_pos[1], mcu_z, *mcu)
                         - cube(mcu_pos[0] + mcu[0] - 7.0, uy - 4.6, mcu_z - EPS, 7.1, 9.2, mcu[2] + 2 * EPS),
            "MCU parts": cube(mcu_pos[0] + 3, mcu_pos[1] + 2.5, mcu_z + mcu[2], 22, 13, 1.2),
            "MCU USB-C": cube(mcu_pos[0] + mcu[0] - 6.9, uy - 4.5, usb_zc - 1.6, 7.5, 9, 3.2),
        }
    ux = mcu_pos[0] + mcu[0] / 2  # XIAO: USB-C and the RF shield on top of the board
    return {
        "MCU board": cube(mcu_pos[0], mcu_pos[1], mcu_z, *mcu),
        "MCU USB-C": cube(ux - 4.5, mcu_pos[1] + mcu[1] - 7.3, mcu_z + mcu[2], 9, 7.5, 3.2),
        "MCU parts": cube(mcu_pos[0] + 1.5, mcu_pos[1] + 1, mcu_z + mcu[2], mcu[0] - 3, 11, 2.2),
    }


def components():
    return {
        "LiPo 502030": cube(batt_pos[0], batt_pos[1], plate_t, *batt),
        **mcu_parts(),
        "display glass": cube(disp_c[0] - disp_panel[0] / 2, disp_c[1] - disp_panel[1] / 2, Ht - top_t - disp_panel[2], *disp_panel),
        "display PCB": cube(disp_c[0] - disp_pcb[0] / 2, disp_c[1] - disp_pcb[1] / 2, Ht - top_t - disp_panel[2] - disp_pcb[2], *disp_pcb),
        "MAX30102": cube(max_c[0] - max_pcb[0] / 2, max_c[1] - max_pcb[1] / 2, plate_t - 0.6, *max_pcb),
        "MAX30102 parts": cube(max_c[0] - 4, max_c[1] - 4, plate_t + 0.4, 8, 8, 1.4),
        "buzzer": cyl(buz_h, buz_d / 2).translate((buz_c[0], buz_c[1], plate_t)),
        "slide switch": cube(sw_x - 3.35, inner_y - 2.6, plate_t, 6.7, 2.6, 1.4),
        "button perfboard": cube(wall + 0.3, -5.5, btn_shelf_z - 1.2, 12, 11, 1.2),
        "tact switch": cube(btn_c[0] - 3, btn_c[1] - 3, btn_shelf_z, 6, 6, btn_tact_h),
        "window": cube(disp_c[0] - (disp_active[0] + 3.8) / 2, -(disp_active[1] + 3.8) / 2, Ht - win_t,
                       disp_active[0] + 3.8, disp_active[1] + 3.8, win_t),
    }


def top_pose(m, angle):
    """Top-frame part -> bottom frame, opened by `angle` degrees (front up)."""
    m = m.translate((0, 0, Hb + gap))
    return m.translate((-hx, 0, -hz)).rotate((0, angle, 0)).translate((hx, 0, hz))


# ================================================================ checks
def check():
    bad = 0
    print("== components vs top shell and each other, mm^3")
    comps = components()
    shells = {"top_cover": top_cover(), "top_plate": top_plate(),
              "button_cap": button_cap().translate((btn_c[0], btn_c[1], Ht - top_t - cap_flange_h))}
    names = list(comps)
    for i, a in enumerate(names):
        for s, sm in shells.items():
            v = (comps[a] ^ sm).volume()
            if v > 0.01:
                print(f"  COLLISION {a} x {s}: {v:.2f}"); bad += 1
        for b in names[i + 1:]:
            v = (comps[a] ^ comps[b]).volume()
            if v > 0.01:
                print(f"  COLLISION {a} x {b}: {v:.2f}"); bad += 1
    print("== top half vs bottom half while opening, mm^3")
    top = {"top_cover": shells["top_cover"], "top_plate": top_plate(), "pad_top": pad_top()}
    bot = {"bottom_shell": bottom_shell(), "pad_bottom": pad_bottom()}
    for ang in (0, 10, 20, 30):
        for tn, tm in top.items():
            tp = top_pose(tm, ang)
            for bn, bm in bot.items():
                v = (tp ^ bm).volume()
                if v > 0.01:
                    print(f"  {ang:2d} deg COLLISION {tn} x {bn}: {v:.2f}"); bad += 1
    print("== finger gap (top pad groove to bottom pad) at the sensor, X =", max_c[0])
    floor = groove_z - groove_r + pad_t
    for ang in (0, 30):
        p = top_pose(Manifold.cube((0.01, 0.01, 0.01)).translate((max_c[0], 0, -top_pad_t + top_pad_groove)), ang)
        print(f"  {ang:2d} deg: {p.bounding_box()[2] - floor:.1f} mm")
    print("OK, no collisions" if not bad else f"{bad} collision(s)")
    return bad


# ================================================================ render
def _raster(parts, elev, azim, size=(900, 620)):
    """Orthographic z-buffer render with flat shading and outlines."""
    el, az = math.radians(elev), math.radians(azim)
    cam = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    right = np.array([-math.sin(az), math.cos(az), 0.0])
    up = np.cross(cam, right)
    light = cam * 0.7 + up * 0.55 - right * 0.35
    light /= np.linalg.norm(light)
    allv = np.concatenate([t.reshape(-1, 3) for t, _ in parts])
    sx_all, sy_all = allv @ right, allv @ up
    w, h = size
    scale = 0.9 * min(w / np.ptp(sx_all), h / np.ptp(sy_all))
    ox = w / 2 - scale * (sx_all.max() + sx_all.min()) / 2
    oy = h / 2 + scale * (sy_all.max() + sy_all.min()) / 2
    zbuf = np.full((h, w), -np.inf)
    img = np.ones((h, w, 3))
    nbuf = np.zeros((h, w, 3))
    for tri, rgb in parts:
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(n, axis=1); ok = ln > 1e-12
        tri, n = tri[ok], n[ok] / ln[ok, None]
        px = ox + scale * (tri @ right)
        py = oy - scale * (tri @ up)
        pz = tri @ cam
        shade = 0.28 + 0.72 * np.abs(n @ light)
        cols = np.clip(np.outer(shade, rgb), 0, 1)
        for k in range(len(tri)):
            x, y, z = px[k], py[k], pz[k]
            x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 1, w - 1)
            y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 1, h - 1)
            if x0 > x1 or y0 > y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-12:
                continue
            a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
            b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
            c = 1 - a - b
            inside = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
            if not inside.any():
                continue
            depth = a * z[0] + b * z[1] + c * z[2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            upd = inside & (depth > sub)
            sub[upd] = depth[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = cols[k]
            nbuf[y0:y1 + 1, x0:x1 + 1][upd] = n[k]
    # outlines: depth jumps and creases
    hit = np.isfinite(zbuf)
    zf = np.where(hit, zbuf, zbuf[hit].min() - 50)
    edge = np.zeros_like(hit)
    for dy, dx in ((0, 1), (1, 0)):
        z2 = np.roll(zf, (-dy, -dx), (0, 1))
        n2 = np.roll(nbuf, (-dy, -dx), (0, 1))
        h2 = np.roll(hit, (-dy, -dx), (0, 1))
        jump = np.abs(zf - z2) > 0.8
        crease = (np.sum(nbuf * n2, axis=2) < 0.8) & hit & h2
        edge |= (jump & (hit | h2)) | crease
    img[edge] *= 0.25
    return img


def render(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    comp_col = {"LiPo 502030": (0.72, 0.74, 0.82), "MCU board": (0.2, 0.35, 0.85), "MCU parts": (0.1, 0.1, 0.12), "MCU USB-C": (0.62, 0.62, 0.65),
                "display glass": (0.15, 0.15, 0.17), "display PCB": (0.1, 0.5, 0.2), "MAX30102": (0.6, 0.25, 0.7),
                "MAX30102 parts": (0.45, 0.18, 0.55), "buzzer": (0.3, 0.3, 0.3), "slide switch": (0.95, 0.55, 0.1),
                "button perfboard": (0.82, 0.66, 0.4), "tact switch": (0.12, 0.12, 0.12), "window": (0.72, 0.88, 0.98)}
    WHITE, GREY, PAD, PIN = (0.96, 0.96, 0.93), (0.78, 0.8, 0.84), (0.38, 0.38, 0.42), (0.35, 0.5, 0.75)

    def scene(angle, with_cover=True, with_comps=True, section=False, lift=0.0, window=True):
        items = [(bottom_shell(), WHITE), (pad_bottom(), PAD), (pin(), PIN)]
        tops = [(top_plate(), GREY), (pad_top(), PAD)]
        if with_cover:
            tops += [(top_cover(), WHITE),
                     (button_cap().translate((btn_c[0], btn_c[1], Ht - top_t - cap_flange_h)), WHITE)]
        if with_comps:
            tops += [(m, comp_col[n]) for n, m in components().items() if window or n != "window"]
        items += [(top_pose(m, angle).translate((0, 0, lift)), c) for m, c in tops]
        if section:
            half = cube(-5, -W, -20, L + 10, W, 80)  # keep y < 0, look from +Y
            items = [(m ^ half, c) for m, c in items]
        out = []
        for m, c in items:
            if m.is_empty():
                continue
            mesh = m.to_mesh()
            v = np.asarray(mesh.vert_properties)[:, :3]
            out.append((v[np.asarray(mesh.tri_verts)], c))
        return out

    views = [
        (dict(angle=0), 30, -130, "closed"),
        (dict(angle=30), 0, -90, "opened 30 deg, side"),
        (dict(angle=0, section=True, window=False), 10, 70, "section at Y=0 (seen from +Y)"),
        (dict(angle=0, with_cover=False, lift=14, window=False), 50, -60, "cover removed, top half lifted 14 mm"),
    ]
    path.parent.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(16, 11), dpi=100)
    for ax, (kw, el, az, title) in zip(axes.flat, views):
        ax.imshow(_raster(scene(**kw), el, az))
        ax.set_title(title, fontsize=13)
        ax.set_axis_off()
    fig.suptitle(f"{variant}: {VARIANTS[variant][2]}", fontsize=15)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    print("wrote", path)


def export_stl(outdir):
    parts = {
        "top_cover": top_cover().rotate((180, 0, 0)),   # print top face down
        "top_plate": top_plate().rotate((180, 0, 0)),   # knuckle up
        "bottom_shell": bottom_shell(),
        "button_cap": button_cap(),
        "pad_top": pad_top(),
        "pad_bottom": pad_bottom(),
    }
    outdir.mkdir(parents=True, exist_ok=True)
    for name, m in parts.items():
        mesh = m.to_mesh()
        v = np.asarray(mesh.vert_properties)[:, :3]
        with open(outdir / f"{name}.stl", "w") as f:
            f.write(f"solid {name}\n")
            for a, b, c in v[np.asarray(mesh.tri_verts)]:
                n = np.cross(b - a, c - a); ln = np.linalg.norm(n); n = n / ln if ln else n
                f.write(f"facet normal {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}\n outer loop\n")
                for p in (a, b, c):
                    f.write(f"  vertex {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n")
                f.write(" endloop\nendfacet\n")
            f.write(f"endsolid {name}\n")
        print("wrote", outdir / f"{name}.stl")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    args = sys.argv[1:]
    names = list(VARIANTS)
    if "--variant" in args:
        i = args.index("--variant")
        v = args[i + 1]
        del args[i:i + 2]
        if v != "all":
            if v not in VARIANTS:
                sys.exit(f"unknown variant {v!r}, choose from: all, {', '.join(VARIANTS)}")
            names = [v]
    args = args or ["check", "render"]
    rc = 0
    for v in names:
        use(v)
        print(f"######## {v}: {VARIANTS[v][2]}")
        if "check" in args:
            rc |= check()
        if "render" in args:
            render(here / "renders" / f"overview-{v}.png")
        if "stl" in args:
            export_stl(here / "stl" / v)
    sys.exit(1 if rc else 0)
