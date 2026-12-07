"""Mock-up of the 0.96" 160x80 screen, drawn at pixel scale.

    uv run --no-project --with matplotlib --with numpy python firmware/mockups/screen_mockup.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

W, H = 160, 80          # display pixels, landscape
SCALE = 6               # output pixels per display pixel


def fs(cap_px):
    """Font size in points for a given cap height in display pixels (dpi 100, cap ~0.72 em)."""
    return cap_px / 0.72 * SCALE * 0.72


def pleth(t):
    """One beat of a fingertip PPG: systolic peak, dicrotic notch, diastolic bump."""
    t = t % 1.0
    return (np.exp(-((t - 0.18) / 0.07) ** 2) * 1.0
            + np.exp(-((t - 0.42) / 0.09) ** 2) * 0.35
            - np.exp(-((t - 0.33) / 0.03) ** 2) * 0.06)


def draw(ax, spo2, pr, pi, batt, alarm=False, title=""):
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), W, H, color="black"))
    num_col = "#ff4040" if alarm else "#33e0ff"
    pr_col = "#7cff4f"
    ax.text(3, 9, "%SpO2", color=num_col, fontsize=fs(6), va="top", family="DejaVu Sans")
    ax.text(3, 47, f"{spo2}", color=num_col, fontsize=fs(24), va="baseline", weight="bold", family="DejaVu Sans")
    ax.text(62, 9, "PR bpm", color=pr_col, fontsize=fs(6), va="top", family="DejaVu Sans")
    ax.text(62, 47, f"{pr}", color=pr_col, fontsize=fs(24), va="baseline", weight="bold", family="DejaVu Sans")
    # PI bar
    ax.text(140, 6, "PI", color="#ffd040", fontsize=fs(6), va="top")
    for i in range(8):
        on = i < round(pi / 10 * 8)
        ax.add_patch(Rectangle((142, 46 - i * 4.2), 9, 3.2, color="#ffd040" if on else "#3a3010"))
    ax.text(140, 50, f"{pi:.1f}", color="#ffd040", fontsize=fs(5), va="top")
    # battery + BLE
    ax.add_patch(Rectangle((128, 2), 10, 5, fill=False, ec="white", lw=1))
    ax.add_patch(Rectangle((138, 3.5), 1.2, 2, color="white"))
    ax.add_patch(Rectangle((129, 3), 8 * batt, 3, color="white"))
    ax.text(113, 1.5, "BLE", color="#4f8cff", fontsize=fs(5), va="top", weight="bold")
    # pleth strip
    x = np.linspace(0, W - 2, 600)
    beats = x / (W / (pr / 60 * 2.2))      # ~2.2 s across the strip
    y = 76 - 20 * pleth(beats) * (0.6 if alarm else 1.0)
    ax.plot(x + 1, y, color="#ffffff", lw=0.35 * SCALE)
    ax.axhline(56, color="#202020", lw=0.2 * SCALE)
    if alarm:
        ax.add_patch(Rectangle((0, 0), W, H, fill=False, ec="#ff4040", lw=0.6 * SCALE))
    ax.set_title(title, fontsize=18)


def main():
    out = Path(__file__).resolve().parents[2] / "hardware" / "renders" / "screen_mockup.png"
    gap, top = 40, 40
    fw, fh = 3 * W * SCALE + 4 * gap, H * SCALE + top + gap
    fig = plt.figure(figsize=(fw / 100, fh / 100), dpi=100)
    axes = [fig.add_axes([(gap + i * (W * SCALE + gap)) / fw, gap / fh, W * SCALE / fw, H * SCALE / fh]) for i in range(3)]
    draw(axes[0], 98, 76, 6.2, 0.8, title="норма")
    draw(axes[1], 86, 118, 1.4, 0.8, alarm=True, title="десатурация + тахикардия (тревога)")
    draw(axes[2], 79, 42, 0.4, 0.3, alarm=True, title="брадикардия, плохая перфузия")
    fig.savefig(out, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main()
