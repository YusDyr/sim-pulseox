"""Mock-up of the 0.96" 128x64 mono OLED (SSD1306) screen, drawn at pixel scale.

    uv run --no-project --with matplotlib --with numpy python firmware/mockups/screen_mockup.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

W, H = 128, 64          # display pixels, landscape
SCALE = 7               # output pixels per display pixel


def fs(cap_px):
    """Font size in points for a given cap height in display pixels (dpi 100, cap ~0.72 em)."""
    return cap_px / 0.72 * SCALE * 0.72


def pleth(t):
    """One beat of a fingertip PPG: systolic peak, dicrotic notch, diastolic bump."""
    t = t % 1.0
    return (np.exp(-((t - 0.18) / 0.07) ** 2) * 1.0
            + np.exp(-((t - 0.42) / 0.09) ** 2) * 0.35
            - np.exp(-((t - 0.33) / 0.03) ** 2) * 0.06)


def draw(ax, spo2, pr, pi, batt, alarm=False, blink=False, title=""):
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), W, H, color="black"))
    on = "#e8f4ff"                     # white OLED
    dim = "#1a1f24"
    ax.text(1, 1, "%SpO2", color=on, fontsize=fs(5), va="top", family="DejaVu Sans")
    ax.text(50, 1, "PR", color=on, fontsize=fs(5), va="top", family="DejaVu Sans")
    if not blink:
        ax.text(0, 31, f"{spo2}", color=on, fontsize=fs(20), va="baseline", weight="bold", family="DejaVu Sans")
    ax.text(49, 31, f"{pr}", color=on, fontsize=fs(20), va="baseline", weight="bold", family="DejaVu Sans")
    # PI bar
    for i in range(6):
        lit = i < round(pi / 10 * 6)
        ax.add_patch(Rectangle((119, 34 - i * 4.6), 7, 3.4, color=on if lit else dim))
    ax.text(103, 35, f"{pi:.1f}", color=on, fontsize=fs(4), va="top", family="DejaVu Sans")
    # battery + BLE + alarm bell
    ax.add_patch(Rectangle((102, 1), 9, 5, fill=False, ec=on, lw=0.15 * SCALE))
    ax.add_patch(Rectangle((111, 2.5), 1.2, 2, color=on))
    ax.add_patch(Rectangle((103, 2), 7 * batt, 3, color=on))
    ax.text(88, 1, "BT", color=on, fontsize=fs(4), va="top", weight="bold")
    if alarm:
        ax.text(76, 1, "!", color=on, fontsize=fs(5), va="top", weight="bold")
    # pleth strip
    x = np.linspace(0, W - 2, 600)
    beats = x / (W / (pr / 60 * 2.2))      # ~2.2 s across the strip
    y = 63 - 18 * pleth(beats) * (0.6 if alarm else 1.0)
    ax.plot(x + 1, y, color=on, lw=0.3 * SCALE)
    ax.set_title(title, fontsize=16)


def main():
    out = Path(__file__).resolve().parents[2] / "hardware" / "renders" / "screen_mockup.png"
    gap, top = 40, 40
    fw, fh = 3 * W * SCALE + 4 * gap, H * SCALE + top + gap
    fig = plt.figure(figsize=(fw / 100, fh / 100), dpi=100)
    axes = [fig.add_axes([(gap + i * (W * SCALE + gap)) / fw, gap / fh, W * SCALE / fw, H * SCALE / fh]) for i in range(3)]
    draw(axes[0], 98, 76, 6.2, 0.8, title="норма")
    draw(axes[1], 86, 118, 1.4, 0.8, alarm=True, blink=False, title="тревога: SpO2 мигает, писк")
    draw(axes[2], 86, 118, 1.4, 0.8, alarm=True, blink=True, title="та же тревога, фаза мигания")
    fig.savefig(out, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main()
