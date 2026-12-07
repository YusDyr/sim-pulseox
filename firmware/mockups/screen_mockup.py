"""Screen mock-ups at pixel scale, one image per display option:

    oled  0.96" 128x64 mono SSD1306      -> hardware/renders/screen-oled.png
    tft   0.96" 160x80 colour IPS ST7735 -> hardware/renders/screen-tft.png

    uv run --no-project --with matplotlib --with numpy python firmware/mockups/screen_mockup.py [oled] [tft]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle


def pleth(t):
    """One beat of a fingertip PPG: systolic peak, dicrotic notch, diastolic bump."""
    t = t % 1.0
    return (np.exp(-((t - 0.18) / 0.07) ** 2) * 1.0
            + np.exp(-((t - 0.42) / 0.09) ** 2) * 0.35
            - np.exp(-((t - 0.33) / 0.03) ** 2) * 0.06)


def draw_oled(ax, S, spo2, pr, pi, batt, alarm=False, blink=False):
    W, H = 128, 64
    fs = lambda cap: cap * S        # noqa: E731  font size (pt at dpi 100) for a cap height in display px
    ax.add_patch(Rectangle((0, 0), W, H, color="black"))
    on, dim = "#e8f4ff", "#1a1f24"     # white OLED
    ax.text(1, 1, "%SpO2", color=on, fontsize=fs(5), va="top")
    ax.text(50, 1, "PR", color=on, fontsize=fs(5), va="top")
    if not blink:
        ax.text(0, 31, f"{spo2}", color=on, fontsize=fs(20), va="baseline", weight="bold")
    ax.text(49, 31, f"{pr}", color=on, fontsize=fs(20), va="baseline", weight="bold")
    for i in range(6):                 # PI bar
        ax.add_patch(Rectangle((119, 34 - i * 4.6), 7, 3.4, color=on if i < round(pi / 10 * 6) else dim))
    ax.text(103, 35, f"{pi:.1f}", color=on, fontsize=fs(4), va="top")
    ax.add_patch(Rectangle((102, 1), 9, 5, fill=False, ec=on, lw=0.15 * S))   # battery, BLE, alarm
    ax.add_patch(Rectangle((111, 2.5), 1.2, 2, color=on))
    ax.add_patch(Rectangle((103, 2), 7 * batt, 3, color=on))
    ax.text(88, 1, "BT", color=on, fontsize=fs(4), va="top", weight="bold")
    if alarm:
        ax.text(76, 1, "!", color=on, fontsize=fs(5), va="top", weight="bold")
    x = np.linspace(0, W - 2, 600)     # pleth strip, ~2.2 s across
    y = 63 - 18 * pleth(x / (W / (pr / 60 * 2.2))) * (0.6 if alarm else 1.0)
    ax.plot(x + 1, y, color=on, lw=0.3 * S)


def draw_tft(ax, S, spo2, pr, pi, batt, alarm=False, blink=False):
    W, H = 160, 80
    fs = lambda cap: cap * S        # noqa: E731
    ax.add_patch(Rectangle((0, 0), W, H, color="black"))
    num_col, pr_col = ("#ff4040" if alarm else "#33e0ff"), "#7cff4f"
    ax.text(3, 9, "%SpO2", color=num_col, fontsize=fs(6), va="top")
    if not blink:
        ax.text(3, 47, f"{spo2}", color=num_col, fontsize=fs(24), va="baseline", weight="bold")
    ax.text(62, 9, "PR bpm", color=pr_col, fontsize=fs(6), va="top")
    ax.text(62, 47, f"{pr}", color=pr_col, fontsize=fs(24), va="baseline", weight="bold")
    ax.text(140, 6, "PI", color="#ffd040", fontsize=fs(6), va="top")
    for i in range(8):
        ax.add_patch(Rectangle((142, 46 - i * 4.2), 9, 3.2, color="#ffd040" if i < round(pi / 10 * 8) else "#3a3010"))
    ax.text(140, 50, f"{pi:.1f}", color="#ffd040", fontsize=fs(5), va="top")
    ax.add_patch(Rectangle((128, 2), 10, 5, fill=False, ec="white", lw=1))
    ax.add_patch(Rectangle((138, 3.5), 1.2, 2, color="white"))
    ax.add_patch(Rectangle((129, 3), 8 * batt, 3, color="white"))
    ax.text(113, 1.5, "BLE", color="#4f8cff", fontsize=fs(5), va="top", weight="bold")
    x = np.linspace(0, W - 2, 600)
    y = 76 - 20 * pleth(x / (W / (pr / 60 * 2.2))) * (0.6 if alarm else 1.0)
    ax.plot(x + 1, y, color="#ffffff", lw=0.35 * S)
    ax.axhline(56, color="#202020", lw=0.2 * S)
    if alarm:
        ax.add_patch(Rectangle((0, 0), W, H, fill=False, ec="#ff4040", lw=0.6 * S))


DISPLAYS = {   # name: (draw, width px, height px, output scale, panels)
    "oled": (draw_oled, 128, 64, 7, [
        (dict(spo2=98, pr=76, pi=6.2, batt=0.8), "норма"),
        (dict(spo2=86, pr=118, pi=1.4, batt=0.8, alarm=True), "тревога: SpO2 мигает, писк"),
        (dict(spo2=86, pr=118, pi=1.4, batt=0.8, alarm=True, blink=True), "та же тревога, фаза мигания"),
    ]),
    "tft": (draw_tft, 160, 80, 6, [
        (dict(spo2=98, pr=76, pi=6.2, batt=0.8), "норма"),
        (dict(spo2=86, pr=118, pi=1.4, batt=0.8, alarm=True), "десатурация + тахикардия (тревога)"),
        (dict(spo2=79, pr=42, pi=0.4, batt=0.3, alarm=True), "брадикардия, плохая перфузия"),
    ]),
}


def render(name, out):
    draw, W, H, S, panels = DISPLAYS[name]
    gap, top = 40, 40
    fw, fh = len(panels) * W * S + (len(panels) + 1) * gap, H * S + top + gap
    fig = plt.figure(figsize=(fw / 100, fh / 100), dpi=100)
    for i, (kw, title) in enumerate(panels):
        ax = fig.add_axes([(gap + i * (W * S + gap)) / fw, gap / fh, W * S / fw, H * S / fh])
        ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect("equal"); ax.axis("off")
        draw(ax, S, **kw)
        ax.set_title(title, fontsize=16)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    renders = Path(__file__).resolve().parents[2] / "hardware" / "renders"
    for name in sys.argv[1:] or list(DISPLAYS):
        render(name, renders / f"screen-{name}.png")
