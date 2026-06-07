"""
Chart generation utilities (matplotlib).
Returns Figure objects so callers can embed them in Streamlit or save to PDF.
"""

import math
import matplotlib
matplotlib.use("Agg")   # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from typing import List

from fuzzy_logic import DomainResult

# Consistent colour palette
PALETTE = {
    "Digital Beginner":    "#E74C3C",
    "Digital Transformer": "#F39C12",
    "Digital Leader":      "#27AE60",
}

DOMAIN_COLORS = ["#3498DB", "#9B59B6", "#E67E22", "#1ABC9C", "#E74C3C"]


# ---------------------------------------------------------------------------
# Radar chart
# ---------------------------------------------------------------------------

def radar_chart(domain_results: List[DomainResult], overall_score: float, classification: str) -> plt.Figure:
    labels = [dr.label for dr in domain_results]
    scores = [dr.scaled_score for dr in domain_results]
    n      = len(labels)

    angles = [math.pi / 2 + 2 * math.pi * i / n for i in range(n)]
    angles_closed = angles + [angles[0]]
    scores_closed = scores + [scores[0]]

    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor("#0F1117")
    ax.set_facecolor("#1A1D27")

    # Grid rings at 1, 2, 3, 4, 5
    ax.set_ylim(0, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], color="#8899AA", fontsize=7)
    ax.yaxis.set_tick_params(pad=2)

    # Reference rings
    for r in [1, 2, 3, 4, 5]:
        ring_a = np.linspace(0, 2 * math.pi, 200)
        ax.plot(ring_a, [r] * 200, color="#2C3E50", linewidth=0.5, linestyle="--")

    # Spoke labels
    ax.set_xticks(angles)
    short_labels = [l.replace(" ", "\n") for l in labels]
    ax.set_xticklabels(short_labels, color="#BDC3C7", fontsize=8)

    # Filled polygon
    color = PALETTE.get(classification, "#3498DB")
    ax.plot(angles_closed, scores_closed, color=color, linewidth=2)
    ax.fill(angles_closed, scores_closed, color=color, alpha=0.25)

    # Data points
    for angle, score, c in zip(angles, scores, DOMAIN_COLORS):
        ax.scatter(angle, score, color=c, s=60, zorder=5)

    # Title
    ax.set_title(
        f"Maturity Radar  •  {overall_score:.2f} / 5.0",
        color="#ECF0F1", fontsize=11, fontweight="bold", pad=18,
    )

    ax.spines["polar"].set_color("#2C3E50")
    ax.grid(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Bar chart
# ---------------------------------------------------------------------------

def bar_chart(domain_results: List[DomainResult], classification: str) -> plt.Figure:
    labels = [dr.label for dr in domain_results]
    scores = [dr.scaled_score for dr in domain_results]
    weights = [dr.weight for dr in domain_results]

    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor("#0F1117")
    ax.set_facecolor("#1A1D27")

    x      = np.arange(len(labels))
    width  = 0.45
    color  = PALETTE.get(classification, "#3498DB")

    bars = ax.bar(x, scores, width, color=DOMAIN_COLORS, edgecolor="#1A1D27", linewidth=0.8, zorder=3)

    # Threshold lines
    ax.axhline(y=2.0, color="#E74C3C", linestyle="--", linewidth=1, alpha=0.6, zorder=2)
    ax.axhline(y=3.5, color="#F39C12", linestyle="--", linewidth=1, alpha=0.6, zorder=2)

    ax.set_ylim(0, 5.4)
    ax.set_xlim(-0.5, len(labels) - 0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=18, ha="right", color="#BDC3C7", fontsize=9)
    ax.set_ylabel("Score (1–5)", color="#BDC3C7", fontsize=9)
    ax.yaxis.set_tick_params(colors="#BDC3C7")
    ax.tick_params(axis="y", colors="#8899AA")
    ax.set_title("Domain Scores with Maturity Thresholds", color="#ECF0F1", fontsize=11, fontweight="bold")

    # Annotate bars with score + weight
    for bar, score, w in zip(bars, scores, weights):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.08,
            f"{score:.2f}\n({int(w*100)}%)",
            ha="center", va="bottom", color="#ECF0F1", fontsize=8,
        )

    # Threshold labels
    ax.text(len(labels) - 0.45, 2.05, "Beginner / Transformer", color="#E74C3C", fontsize=7, va="bottom")
    ax.text(len(labels) - 0.45, 3.55, "Transformer / Leader",   color="#F39C12", fontsize=7, va="bottom")

    # Legend patches
    legend_patches = [
        mpatches.Patch(color="#E74C3C", label="Digital Beginner (0–2)"),
        mpatches.Patch(color="#F39C12", label="Digital Transformer (2–3.5)"),
        mpatches.Patch(color="#27AE60", label="Digital Leader (3.5–5)"),
    ]
    ax.legend(handles=legend_patches, loc="upper left", fontsize=7,
              facecolor="#1A1D27", edgecolor="#2C3E50", labelcolor="#BDC3C7")

    ax.spines["bottom"].set_color("#2C3E50")
    ax.spines["left"].set_color("#2C3E50")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.yaxis.grid(True, color="#2C3E50", linewidth=0.5, zorder=0)

    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Gauge / speedometer chart
# ---------------------------------------------------------------------------

def gauge_chart(score: float, classification: str) -> plt.Figure:
    """Half-circle gauge showing overall maturity score."""
    fig, ax = plt.subplots(figsize=(5, 3), subplot_kw={"projection": "polar"})
    fig.patch.set_facecolor("#0F1117")
    ax.set_facecolor("#0F1117")

    # Only upper half
    ax.set_thetamin(0)
    ax.set_thetamax(180)

    # Background arc segments for tiers
    segment_data = [
        (0,   2.0, "#E74C3C"),    # Beginner  (0–2 maps to 0°–72°)
        (2.0, 3.5, "#F39C12"),    # Transformer (72°–126°)
        (3.5, 5.0, "#27AE60"),    # Leader (126°–180°)
    ]
    for lo, hi, col in segment_data:
        t_lo = lo / 5.0 * math.pi
        t_hi = hi / 5.0 * math.pi
        theta = np.linspace(t_lo, t_hi, 100)
        ax.fill_between(theta, 0.6, 1.0, color=col, alpha=0.35)

    # Needle
    needle_angle = (score / 5.0) * math.pi
    ax.annotate(
        "", xy=(needle_angle, 0.85), xytext=(needle_angle, 0.0),
        arrowprops=dict(arrowstyle="-|>", color="white", lw=2.5),
    )

    # Score label
    ax.text(
        math.pi / 2, -0.25, f"{score:.2f}",
        ha="center", va="center", fontsize=22, fontweight="bold",
        color=PALETTE.get(classification, "white"),
        transform=ax.transData,
    )
    ax.text(
        math.pi / 2, -0.52, classification,
        ha="center", va="center", fontsize=10, color="#BDC3C7",
        transform=ax.transData,
    )

    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines["polar"].set_visible(False)
    fig.tight_layout()
    return fig
