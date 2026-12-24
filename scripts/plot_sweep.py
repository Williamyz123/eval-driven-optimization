#!/usr/bin/env python3
"""JSON-driven single-parameter sweep plotter for optimization tree node notes.

Plots one or more metrics on the left y-axis, an optional secondary series on
the right y-axis (supporting null gaps), horizontal baseline/constraint lines,
and an optional knee marker.

Usage:
  python3 scripts/plot_sweep.py examples/threshold-sweep.json -o /tmp/sweep.png
  python3 scripts/plot_sweep.py sweeps.json --out-dir optimization/nodes/assets

Single-sweep JSON schema:
{
  "title": "confidence_threshold sweep (1k items, 5-run mean)",
  "xlabel": "confidence_threshold",
  "x": [0.5, 0.6, 0.7, 0.8, 0.9],
  "left_ylabel": "Score",
  "left_ylim": [0.5, 1.0],
  "left_series": [
    {"label": "precision", "values": [0.71, 0.78, 0.85, 0.89, 0.93]},
    {"label": "recall", "values": [0.94, 0.91, 0.86, 0.79, 0.64]}
  ],
  "right_ylabel": "Escalation %",
  "right_series": {"label": "escalation_rate_pct", "values": [62, 48, 35, 22, 11]},
  "hlines": [
    {"label": "precision floor (0.85)", "value": 0.85, "color": "#dc2626", "style": ":"}
  ],
  "knee": {"x": 0.75, "label": "chosen knee (0.75)"}
}

Multi-sweep JSON schema:
{"sweeps": {"sweep-a": { ...single-sweep... }, "sweep-b": { ... }}}
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any


DEFAULT_COLORS = ["#2563eb", "#16a34a", "#9333ea", "#0891b2", "#4f46e5"]
DEFAULT_MARKERS = ["o-", "s-", "^-", "v-", "P-"]


def plot_sweep(cfg: dict[str, Any], out_path: str) -> str:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        raise RuntimeError(
            "matplotlib is required for plot_sweep.py. Install it with: pip install matplotlib"
        ) from None

    x = cfg["x"]
    fig, ax1 = plt.subplots(figsize=(7.2, 4.3))

    for idx, series in enumerate(cfg["left_series"]):
        values = series["values"]
        if len(values) != len(x):
            raise ValueError(
                f"Series {series['label']!r} length ({len(values)}) does not match x ({len(x)})"
            )
        pts_x = [xi for xi, yv in zip(x, values) if yv is not None]
        pts_y = [yv for yv in values if yv is not None]
        style = series.get("style", DEFAULT_MARKERS[idx % len(DEFAULT_MARKERS)])
        color = series.get("color", DEFAULT_COLORS[idx % len(DEFAULT_COLORS)])
        ax1.plot(pts_x, pts_y, style, color=color, label=series["label"], linewidth=2)

    for hline in cfg.get("hlines", []):
        ax1.axhline(
            hline["value"],
            color=hline.get("color", "#6b7280"),
            linestyle=hline.get("style", "--"),
            linewidth=1.3,
            alpha=hline.get("alpha", 0.8),
            label=hline["label"],
        )

    ax1.set_xlabel(cfg.get("xlabel", "parameter"))
    ax1.set_ylabel(cfg.get("left_ylabel", "metric"))
    if "left_ylim" in cfg:
        ax1.set_ylim(cfg["left_ylim"][0], cfg["left_ylim"][1])
    ax1.grid(True, alpha=0.3)

    knee = cfg.get("knee")
    if knee is not None:
        kx = knee["x"]
        ax1.axvline(kx, color="#f59e0b", linestyle="-", linewidth=1.6, alpha=0.7)
        y_lo, y_hi = ax1.get_ylim()
        ax1.annotate(
            knee.get("label", f"knee={kx}"),
            xy=(kx, y_lo + 0.08 * (y_hi - y_lo)),
            fontsize=8,
            color="#b45309",
            ha="center",
            va="bottom",
            bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "alpha": 0.8, "edgecolor": "none"},
        )

    lines_1, labels_1 = ax1.get_legend_handles_labels()
    right_series = cfg.get("right_series")
    if right_series is not None:
        r_vals = right_series["values"]
        if len(r_vals) != len(x):
            raise ValueError(
                f"Right series {right_series['label']!r} length ({len(r_vals)}) does not match x ({len(x)})"
            )
        rx = [xi for xi, yv in zip(x, r_vals) if yv is not None]
        ry = [yv for yv in r_vals if yv is not None]
        if ry:
            ax2 = ax1.twinx()
            r_color = right_series.get("color", "#ea580c")
            ax2.plot(rx, ry, "D--", color=r_color, label=right_series["label"], linewidth=1.6, markersize=5)
            ax2.set_ylabel(cfg.get("right_ylabel", right_series["label"]), color=r_color)
            ax2.tick_params(axis="y", labelcolor=r_color)
            if "right_ylim" in cfg:
                ax2.set_ylim(cfg["right_ylim"][0], cfg["right_ylim"][1])
            else:
                ax2.set_ylim(0, max(ry) * 1.25 if max(ry) > 0 else 1)
            lines_2, labels_2 = ax2.get_legend_handles_labels()
            ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc="best", fontsize=7.5, framealpha=0.9)
        else:
            ax1.legend(loc="best", fontsize=7.5, framealpha=0.9)
    else:
        ax1.legend(loc="best", fontsize=7.5, framealpha=0.9)

    ax1.set_title(cfg.get("title", "Parameter Sweep"), fontsize=10.5)
    fig.tight_layout()

    parent = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(parent, exist_ok=True)
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Plot single-parameter sweep JSON files for optimization tree node notes."
    )
    parser.add_argument("sweep_json", help="Path to single-sweep or multi-sweep JSON")
    parser.add_argument("-o", "--output", default=None, help="Output PNG path (single-sweep mode)")
    parser.add_argument("--out-dir", default="optimization/nodes/assets", help="Output directory (multi-sweep mode)")
    args = parser.parse_args(argv)

    try:
        with open(args.sweep_json, encoding="utf-8") as fh:
            data = json.load(fh)
        if "sweeps" in data:
            for key, cfg in data["sweeps"].items():
                out = os.path.join(args.out_dir, f"{key}.png")
                print(f"saved: {plot_sweep(cfg, out)}")
        else:
            out = args.output or os.path.join(
                args.out_dir,
                f"{os.path.splitext(os.path.basename(args.sweep_json))[0]}.png",
            )
            print(f"saved: {plot_sweep(data, out)}")
    except (OSError, json.JSONDecodeError, KeyError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
