"""Dimensioned drawings (A4 landscape, scale 2:1) and true-scale screen images, per variant.

    uv run --no-project --with manifold3d --with matplotlib --with numpy python hardware/drawings.py [--variant NAME|all]

Writes:
    drawings/<variant>.pdf      sheet 1: layout (top view + section), sheet 2: top cover (differs per variant)
    drawings/<variant>.png      preview of sheet 1
    drawings/common.pdf, .png   parts that are the same in every variant: top plate, bottom shell, button cap
    renders/face-<variant>.png  the closed device from above with the screen mock-up in the window

Geometry comes from model.py (use(<variant>)), so the drawings always match the model and the STL.
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model as M  # noqa: E402

A4 = (297, 210)        # mm, landscape
SCALE = 2.0            # paper mm per model mm
MM = 1 / 25.4
WHITE, GREY, PADC = "#f4f4ef", "#c8ccd4", "#7a7a80"
COMP = {"LiPo 502030": "#b8bdd1", "MCU board": "#3359d9", "MCU parts": "#222222", "MCU USB-C": "#9e9ea6",
        "display glass": "#262629", "display PCB": "#1a8033", "MAX30102": "#9940b3", "MAX30102 parts": "#73308c",
        "buzzer": "#4d4d4d", "slide switch": "#f28c1a", "button perfboard": "#d1a866", "tact switch": "#1f1f1f",
        "window": "#b8e0fa"}
ORDER = ["LiPo 502030", "buzzer", "slide switch", "MAX30102", "MAX30102 parts", "MCU board", "MCU parts",
         "MCU USB-C", "button perfboard", "tact switch", "display PCB", "display glass"]


# ---------------------------------------------------------------- geometry -> 2D
def top(m):                 # silhouette seen from +Z: (x, y)
    return m.project().to_polygons()


def at_z(m, z):             # section at Z: (x, y)
    return m.slice(z).to_polygons()


def at_y(m, y0):            # section at Y = y0, seen from -Y: (x, z)
    return m.rotate((-90, 0, 0)).slice(-y0).to_polygons()


def at_x(m, x0):            # section at X = x0, seen from +X: (y, z)
    # rotate about Y by +90: x' = z, z' = -x; then swap to (y, z)
    return [np.asarray(p)[:, ::-1] for p in m.rotate((0, 90, 0)).slice(-x0).to_polygons()]


def fill(ax, polys, fc, ec="k", lw=0.35, alpha=1.0, z=1, hatch=None):
    if not len(polys):
        return
    verts, codes = [], []
    for p in polys:
        p = np.asarray(p)
        verts += list(p) + [p[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(p) - 1) + [MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z, hatch=hatch))


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def dim(ax, a, b, off, text=None, fs=6.5):
    """Horizontal or vertical dimension from a to b, dimension line offset by `off` (model mm)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    horiz = abs(b[0] - a[0]) >= abs(b[1] - a[1])
    if horiz:
        y = a[1] + off
        pa, pb = (a[0], y), (b[0], y)
        ext = [((a[0], a[1]), (a[0], y + np.sign(off) * 0.8)), ((b[0], b[1]), (b[0], y + np.sign(off) * 0.8))]
        val, tp, rot = abs(b[0] - a[0]), ((a[0] + b[0]) / 2, y + 0.5), 0
    else:
        x = a[0] + off
        pa, pb = (x, a[1]), (x, b[1])
        ext = [((a[0], a[1]), (x + np.sign(off) * 0.8, a[1])), ((b[0], b[1]), (x + np.sign(off) * 0.8, b[1]))]
        val, tp, rot = abs(b[1] - a[1]), (x - 0.5, (a[1] + b[1]) / 2), 90
    for p, q in ext:
        if off:
            ax.plot(*zip(p, q), color="#444", lw=0.3, zorder=5)
    ax.annotate("", pa, pb, arrowprops=dict(arrowstyle="<|-|>", lw=0.35, color="#222", shrinkA=0, shrinkB=0,
                                            mutation_scale=4), zorder=5)
    ax.text(*tp, text or fmt(val), fontsize=fs, rotation=rot, ha="center", va="bottom" if horiz else "center",
            zorder=6, bbox=dict(fc="white", ec="none", pad=0.15, alpha=0.85))


def label(ax, xy, text, to=None, fs=5.8):
    if to is None:
        ax.text(*xy, text, fontsize=fs, zorder=6)
    else:
        ax.annotate(text, to, xy, fontsize=fs, zorder=6, arrowprops=dict(arrowstyle="-", lw=0.3, color="#555"))


def view(fig, x_mm, y_mm, xlim, ylim, title):
    """Axes placed on the sheet so that 1 model mm = SCALE paper mm."""
    w, h = (xlim[1] - xlim[0]) * SCALE, (ylim[1] - ylim[0]) * SCALE
    ax = fig.add_axes([x_mm / A4[0], y_mm / A4[1], w / A4[0], h / A4[1]])
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    fig.text(x_mm / A4[0], (y_mm + h + 1.5) / A4[1], title, fontsize=7.5, weight="bold")
    return ax


def sheet(title, sub):
    fig = plt.figure(figsize=(A4[0] * MM, A4[1] * MM))
    fig.text(0.025, 0.955, title, fontsize=11, weight="bold")
    fig.text(0.025, 0.93, sub, fontsize=7.5)
    fig.text(0.975, 0.02, "sim-pulseox · размеры в мм · масштаб 2:1 при печати A4 без подгонки · drawings.py из model.py",
             fontsize=6, ha="right", color="#555")
    fig.add_artist(plt.Rectangle((0.012, 0.012), 0.976, 0.976, fill=False, lw=0.6, transform=fig.transFigure))
    return fig


def rng(a, b):
    return f"{a:.1f}…{b:.1f}"


# ---------------------------------------------------------------- sheet 1: layout
def sheet_layout(variant):
    board, _, desc = M.VARIANTS[variant]
    fig = sheet(f"Компоновка верхней половины — {variant}", f"{desc}. Вид сверху сквозь крышку и разрез по оси пальца.")
    comps, cover, plate = M.components(), M.top_cover(), M.top_plate()
    XL, YL = (-4, M.L + 4), (-M.W / 2 - 5, M.W / 2 + 4)

    ax = view(fig, 10, 100, XL, YL, "Вид сверху, крышка прозрачная")
    fill(ax, top(cover), WHITE, lw=0.5)
    fill(ax, at_z(cover, M.plate_t + 3), GREY, lw=0.3)
    fill(ax, top(plate), "#e2e5ea", lw=0.25, alpha=0.6)
    for n in ORDER:
        fill(ax, top(comps[n]), COMP[n], lw=0.3, alpha=0.3 if n.startswith("display") else 0.8, z=2)
    b = comps["MCU board"].bounding_box()
    dim(ax, (0, -M.W / 2), (M.L, -M.W / 2), -3.0)
    dim(ax, (M.L, -M.W / 2), (M.L, M.W / 2), 2.5)
    dim(ax, (0, b[1]), (b[0], b[1]), 0)
    dim(ax, (b[0], b[1]), (b[3], b[1]), -1.4 if board == "supermini" else -2.0)
    dim(ax, (b[0], b[1]), (b[0], b[4]), -1.5)
    label(ax, (b[0] + 1, b[4] + 1.5), "плата МК", to=((b[0] + b[3]) / 2, b[4] - 0.5))

    ax = view(fig, 10, 22, XL, (-2, M.Ht + 3), "Разрез по Y = 0 (вид с −Y)")
    fill(ax, at_y(cover, 0), WHITE, lw=0.5, hatch="////")
    fill(ax, at_y(plate, 0), GREY, lw=0.4, hatch="\\\\\\\\")
    fill(ax, at_y(M.button_cap().translate((M.btn_c[0], M.btn_c[1], M.Ht - M.top_t - M.cap_flange_h)), 0), WHITE)
    for n in ORDER + ["window"]:
        fill(ax, at_y(comps[n], 0), COMP[n], lw=0.3, z=2)
    dim(ax, (0, 0), (0, M.Ht), -2.0)
    dim(ax, (M.L, 0), (M.L, M.plate_t), 1.8)
    bb = comps["MCU board"].bounding_box()
    dim(ax, (bb[3], 0), (bb[3], bb[2]), 2.2 if board == "xiao" else -2.5, f"{bb[2]:.1f}")

    rows = [("Узел", "X", "Y", "Z")]
    for n in ["MCU board", "MCU parts", "MCU USB-C", "LiPo 502030", "MAX30102", "display glass", "display PCB",
              "buzzer", "slide switch", "tact switch", "button perfboard"]:
        q = comps[n].bounding_box()
        rows.append((n, rng(q[0], q[3]), rng(q[1], q[4]), rng(q[2], q[5])))
    fig.text(0.6, 0.865, "Габариты узлов, мм (Z — от низа верхней половины)", fontsize=7.5, weight="bold")
    for i, r in enumerate(rows):
        for j, (c, x) in enumerate(zip(r, (0.6, 0.73, 0.81, 0.89))):
            fig.text(x, 0.835 - i * 0.025, c, fontsize=6.3, weight="bold" if i == 0 else None,
                     color=COMP.get(r[0], "k") if (j == 0 and i) else "k")
    usb = "в торец за петлёй (+X), мид-маунт в вырезе платы" if M.usb_side == "end" else "в правую стенку (+Y), разъём сверху платы"
    fig.text(0.6, 0.52, "\n".join([
        f"USB-C {usb}; центр по Z = {M.usb_zc:.1f}.",
        f"Окно: проём {fmt(M.disp_active[0] + 0.6)}×{fmt(M.disp_active[1] + 0.6)}, выемка под стекло "
        f"{fmt(M.disp_active[0] + 4)}×{fmt(M.disp_active[1] + 4)}×{M.win_t}.",
        f"Экран: видимая область {fmt(M.disp_active[0])}×{fmt(M.disp_active[1])}, "
        f"панель {fmt(M.disp_panel[0])}×{fmt(M.disp_panel[1])}×{M.disp_panel[2]},",
        f"плата модуля {fmt(M.disp_pcb[0])}×{fmt(M.disp_pcb[1])}×{M.disp_pcb[2]}.",
        "Размеры покупных деталей типовые (MEASURE в model.py).",
        "Перед печатью измерить и перезапустить model.py check.",
    ]), fontsize=6.5, va="top", linespacing=1.6)
    return fig


# ---------------------------------------------------------------- sheet 2: top cover
def sheet_cover(variant):
    _, _, desc = M.VARIANTS[variant]
    fig = sheet(f"Верхняя крышка (top_cover) — {variant}", f"{desc}. PETG, печать лицом на стол.")
    c = M.top_cover()
    XL, YL = (-4, M.L + 4), (-M.W / 2 - 4, M.W / 2 + 4)

    ax = view(fig, 10, 102, XL, YL, "Вид сверху")
    fill(ax, top(c), WHITE, lw=0.5)
    fill(ax, at_z(c, M.Ht - 0.3), "#e6e6e0", lw=0.3)
    aw = (M.disp_active[0] + 0.6, M.disp_active[1] + 0.6)
    rw = (M.disp_active[0] + 4, M.disp_active[1] + 4)
    x0, y0 = M.disp_c[0] - aw[0] / 2, M.disp_c[1] - aw[1] / 2
    dim(ax, (x0, y0), (x0 + aw[0], y0), -(rw[1] - aw[1]) / 2 - 2.5, f"проём {fmt(aw[0])}")
    dim(ax, (x0 + aw[0], y0), (x0 + aw[0], y0 + aw[1]), (rw[0] - aw[0]) / 2 + 2.0, fmt(aw[1]))
    dim(ax, (M.disp_c[0] - rw[0] / 2, M.disp_c[1] + rw[1] / 2), (M.disp_c[0] + rw[0] / 2, M.disp_c[1] + rw[1] / 2), 2.0,
        f"выемка {fmt(rw[0])}×{fmt(rw[1])}, глуб. {M.win_t}")
    dim(ax, (0, -M.W / 2), (M.disp_c[0], -M.W / 2), -3.0, f"{fmt(M.disp_c[0])} центр окна")
    dim(ax, (0, M.W / 2), (M.btn_c[0], M.W / 2), 2.5)
    label(ax, (M.btn_c[0] - 6, -M.W / 2 + 2.5), "отв. ⌀5.4 (кнопка)", to=(M.btn_c[0], M.btn_c[1] - 2.7))
    label(ax, (M.hx - 4, M.W / 2 + 1.2), "рифление 4×0.9×0.4, шаг 1.8")
    dim(ax, (M.L, -M.W / 2), (M.L, M.W / 2), 2.5)

    ax = view(fig, 10, 12, XL, (-M.W / 2 - 2.5, M.W / 2 + 2.5), f"Снизу, разрез Z = {fmt(M.plate_t + 1)}: бобышки под саморезы M2")
    fill(ax, at_z(c, M.plate_t + 1), WHITE, lw=0.4, hatch="////")
    for x, y in M.boss_pos:
        label(ax, (x + (2.6 if x < 30 else -16.5), y + (2.0 if y > 0 else -3.2)),
              f"({fmt(x)}; {fmt(y)}) ⌀{M.boss_d}/⌀{M.screw_pilot}")
    dim(ax, (M.boss_pos[1][0], M.boss_pos[1][1]), (M.boss_pos[3][0], M.boss_pos[1][1]), -3.5)

    if M.usb_side == "end":
        ax = view(fig, 170, 120, (-M.W / 2 - 3, M.W / 2 + 3), (-2, M.Ht + 3), f"Торец, разрез X = {fmt(M.L - 0.5)}: вырез USB-C")
        fill(ax, at_x(c, M.L - 0.5), WHITE, lw=0.5, hatch="////")
        uy = M.mcu_pos[1] + M.mcu[1] / 2
        zt, zb = M.usb_zc + M.usb_h / 2, M.usb_zc - M.usb_h / 2
        dim(ax, (uy - M.usb_w / 2, zt), (uy + M.usb_w / 2, zt), M.Ht - zt + 1.0)
        dim(ax, (uy + M.usb_w / 2, zb), (uy + M.usb_w / 2, zt), 3.5)
        dim(ax, (uy, 0), (uy, M.usb_zc), 0, f"{M.usb_zc:.1f}")
        label(ax, (-M.W / 2, -1.6), "снаружи выемка 12.5×7, глуб. 1, под корпус штекера")
    ax = view(fig, 160, 30, (-4, M.L + 4), (-2, M.Ht + 3),
              f"Правая стенка (+Y), разрез Y = {fmt(M.W / 2 - 0.5)}: звук, выключатель" + (", USB-C" if M.usb_side == "side" else ""))
    fill(ax, at_y(c, M.W / 2 - 0.5), WHITE, lw=0.5, hatch="////")
    dim(ax, (M.sw_x - 2, M.plate_t + 2), (M.sw_x + 2, M.plate_t + 2), 3.0, "4×2")
    dim(ax, (M.buz_c[0] - 2.5, M.plate_t + M.buz_h / 2 + 0.75), (M.buz_c[0] + 2.5, M.plate_t + M.buz_h / 2 + 0.75), 4.0,
        "3×⌀1.5, шаг 2.5")
    dim(ax, (0, M.plate_t), (M.buz_c[0], M.plate_t), -3.0, f"{fmt(M.buz_c[0])}")
    if M.usb_side == "side":
        ux = M.mcu_pos[0] + M.mcu[0] / 2
        zt, zb = M.usb_zc + M.usb_h / 2, M.usb_zc - M.usb_h / 2
        dim(ax, (ux - M.usb_w / 2, zt), (ux + M.usb_w / 2, zt), M.Ht - zt + 1.0)
        dim(ax, (ux + M.usb_w / 2, zb), (ux + M.usb_w / 2, zt), 2.5)
        dim(ax, (M.buz_c[0] + 3, M.plate_t - 0.2), (ux, M.plate_t - 0.2), -2.6, f"{ux:.1f} центр USB-C")
    return fig


# ---------------------------------------------------------------- common parts
def sheet_common():
    fig = sheet("Общие детали — одинаковы во всех вариантах", "Верхняя пластина, нижняя половина, колпачок кнопки. PETG.")
    p, b = M.top_plate(), M.bottom_shell()
    XL = (-4, M.L + 4)
    ax = view(fig, 10, 95, XL, (-M.W / 2 - 5, M.W / 2 + 5), "Верхняя пластина (top_plate), вид сверху")
    fill(ax, top(p), GREY, lw=0.5)
    fill(ax, at_z(p, M.plate_t - 0.3), "#dfe2e8", lw=0.3)
    mw, mp = M.max_win, (M.max_pcb[0] + 0.4, M.max_pcb[1] + 0.4)
    dim(ax, (M.max_c[0] - mw[0] / 2, -mw[1] / 2), (M.max_c[0] + mw[0] / 2, -mw[1] / 2), -(mp[1] - mw[1]) / 2 - 2.0,
        f"окно {fmt(mw[0])}×{fmt(mw[1])}")
    dim(ax, (M.max_c[0] - mp[0] / 2, mp[1] / 2), (M.max_c[0] + mp[0] / 2, mp[1] / 2), 2.0, f"выемка {fmt(mp[0])}×{fmt(mp[1])}×0.6")
    dim(ax, (0, -M.W / 2), (M.max_c[0], -M.W / 2), -3.0, f"{fmt(M.max_c[0])} датчик")
    w0 = M.wall + M.clr
    dim(ax, (w0, M.W / 2 - w0), (M.L - w0, M.W / 2 - w0), 3.5)
    dim(ax, (M.L - w0, -(M.W / 2 - w0)), (M.L - w0, M.W / 2 - w0), 3.0)
    label(ax, (1, -M.W / 2 - 4.3), f"4 отв. ⌀{M.screw_clear} с зенковкой ⌀4 под M2 потай, оси как у бобышек крышки")

    ax = view(fig, 10, 64, XL, (-7, M.plate_t + 3), "Пластина, разрез Y = 0: кулачок петли")
    fill(ax, at_y(p, 0), GREY, lw=0.5, hatch="\\\\\\\\")
    dim(ax, (0, M.plate_t), (M.hx, M.plate_t), 1.5)
    label(ax, (M.hx - 30, -6), f"ось ⌀{M.pin_d}: X = {M.hx}, Z = {M.hz_plate} от низа пластины", to=(M.hx, M.hz_plate))

    ax = view(fig, 10, 22, XL, (-2, M.Hb + 3), "Нижняя половина (bottom_shell), разрез Y = 0, с вкладышем и осью")
    fill(ax, at_y(b, 0), WHITE, lw=0.5, hatch="////")
    fill(ax, at_y(M.pad_bottom(), 0), PADC, lw=0.3)
    fill(ax, at_y(M.pin(), 0), "#5a7fbf", lw=0.3)
    dim(ax, (0, 0), (0, M.Hb), -2.0)
    dim(ax, (0, M.Hb), (M.groove_end, M.Hb), 1.5, f"ложемент R{M.groove_r} до X = {M.groove_end}")
    dim(ax, (M.hx, 0), (M.hx, M.hz), 4.5, f"ось Z = {fmt(M.hz)}")
    dim(ax, (0, 0), (M.hx, 0), -1.5)

    ax = view(fig, 170, 118, (-M.W / 2 - 3, M.W / 2 + 3), (-4, M.Hb + 3), f"Нижняя половина, разрез X = {M.hx}: проушины")
    fill(ax, at_x(b, M.hx), WHITE, lw=0.5, hatch="////")
    k = M.knuckle_w / 2 + M.ear_clr
    dim(ax, (-k, M.hz + 3), (k, M.hz + 3), 0.5, f"{fmt(2 * k)} под кулачок")
    dim(ax, (-M.W / 2, 0), (M.W / 2, 0), -2.8)

    ax = view(fig, 170, 75, (-5, 5), (-1.5, 5.5), "Колпачок кнопки")
    fill(ax, at_y(M.button_cap(), 0), WHITE, lw=0.5, hatch="////")
    dim(ax, (-3.75, 0), (3.75, 0), -0.5, "⌀7.5")
    dim(ax, (-2.5, M.cap_flange_h + M.top_t + 0.5), (2.5, M.cap_flange_h + M.top_t + 0.5), 0.4, "⌀5")
    fig.text(0.72, 0.43, "\n".join([
        "TPU 95A: pad_top (подушка верха, 3 мм),",
        "pad_bottom (вкладыш ложемента, 1.5 мм).",
        "Ось: стальной пруток ⌀2 × 35.",
        "Пружина кручения: проволока 0.5–0.6,",
        "внутр. ⌀2.3–2.5, 3–4 витка, лапки ~10 мм."]), fontsize=6.3, va="top", linespacing=1.6)
    return fig


# ---------------------------------------------------------------- face image
def load_mockup():
    spec = importlib.util.spec_from_file_location("screen_mockup", HERE.parent / "firmware" / "mockups" / "screen_mockup.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def face(variant, out):
    _, disp, desc = M.VARIANTS[variant]
    draw, Wp, Hp, _, panels = load_mockup().DISPLAYS[disp]
    c = M.top_cover()
    px_mm = M.disp_active[0] / Wp                     # display pixel pitch, mm
    k = 3.0                                           # image px per model mm (at dpi 100 -> 3 = ~1.3:1 on screen)
    fig = plt.figure(figsize=(2 * (M.L + 8) * k / 100 * 3.2, (M.W + 14) * k / 100 * 3.2), dpi=100)
    for i, (kw, title) in enumerate(panels[:2]):
        ax = fig.add_axes([i / 2 + 0.01, 0.02, 0.48, 0.86])
        ax.set_xlim(-4, M.L + 4); ax.set_ylim(-M.W / 2 - 4, M.W / 2 + 4); ax.set_aspect("equal"); ax.axis("off")
        fill(ax, top(c), "#f0f0ea", lw=0.8)
        fill(ax, at_z(c, M.Ht - 0.3), "#e4e4dc", lw=0.4)
        rw = (M.disp_active[0] + 4, M.disp_active[1] + 4)
        ax.add_patch(plt.Rectangle((M.disp_c[0] - rw[0] / 2, M.disp_c[1] - rw[1] / 2), *rw, fc="#08080a", ec="#666", lw=0.5, zorder=2))
        sub = ax.inset_axes([M.disp_c[0] - M.disp_active[0] / 2, M.disp_c[1] - M.disp_active[1] / 2, *M.disp_active],
                            transform=ax.transData, zorder=3)
        sub.set_xlim(0, Wp); sub.set_ylim(Hp, 0); sub.axis("off")
        # font size: S pt per display px; one display px is px_mm model mm on screen
        S = px_mm * fig.get_size_inches()[0] * 72 * 0.48 / (M.L + 8)
        draw(sub, S, **kw)
        ax.add_patch(plt.Circle(M.btn_c, 2.5, fc="#e8e8e2", ec="#777", lw=0.6, zorder=3))
        ax.set_title(title, fontsize=11)
    fig.suptitle(f"{variant}: {desc} — вид сверху, экран в окне в масштабе", fontsize=12)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    args = sys.argv[1:]
    names = list(M.VARIANTS)
    if "--variant" in args and args[args.index("--variant") + 1] != "all":
        names = [args[args.index("--variant") + 1]]
    out = HERE / "drawings"
    out.mkdir(exist_ok=True)
    for v in names:
        M.use(v)
        figs = (sheet_layout(v), sheet_cover(v))
        with PdfPages(out / f"{v}.pdf") as pdf:
            for f in figs:
                pdf.savefig(f)
        figs[0].savefig(out / f"{v}.png", dpi=130)
        figs[1].savefig(out / f"{v}-cover.png", dpi=130)
        for f in figs:
            plt.close(f)
        print("wrote", out / f"{v}.pdf")
        face(v, HERE / "renders" / f"face-{v}.png")
    M.use(M.DEFAULT_VARIANT)
    f = sheet_common()
    with PdfPages(out / "common.pdf") as pdf:
        pdf.savefig(f)
    f.savefig(out / "common.png", dpi=130)
    plt.close(f)
    print("wrote", out / "common.pdf")
