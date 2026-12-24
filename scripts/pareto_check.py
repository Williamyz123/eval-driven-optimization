#!/usr/bin/env python3
"""Deterministic Pareto frontier and dominance checker for optimization trees.

Zero external dependencies (Python 3 stdlib only).

Avoids eyeballing multi-objective trade-offs (e.g., mistaking "4 improved, 1 worse"
for dominance). Compares every pair of nodes per metric with noise tolerance,
computes the non-dominated Pareto frontier, and optionally filters by hard
constraints.

Usage:
  python3 scripts/pareto_check.py examples/routing-nodes.json
  python3 scripts/pareto_check.py examples/routing-nodes.json --hard "precision>=0.85,cost_per_1k_usd<=4.0"
  python3 scripts/pareto_check.py examples/routing-nodes.json --hard "precision>=0.85" --json
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any


VALID_OPS = (">=", "<=", ">", "<")


def cmp_metric(a: float, b: float, direction: str, noise: float) -> int:
    """Return +1 if a is better than b, -1 if b is better, or 0 if tied within noise."""
    if direction not in ("max", "min"):
        raise ValueError(f"Invalid direction {direction!r}; expected 'max' or 'min'")
    diff = a - b
    if abs(diff) <= noise:
        return 0
    better = diff > 0 if direction == "max" else diff < 0
    return 1 if better else -1


def relation(
    node_a: dict[str, Any],
    node_b: dict[str, Any],
    directions: dict[str, str],
    noise: dict[str, float],
) -> tuple[str, dict[str, int]]:
    """Compare node_a vs node_b across all configured metrics."""
    wins = 0
    losses = 0
    per_metric: dict[str, int] = {}
    for metric, direction in directions.items():
        if metric not in node_a["metrics"]:
            raise ValueError(f"Node {node_a['name']!r} missing metric {metric!r}")
        if metric not in node_b["metrics"]:
            raise ValueError(f"Node {node_b['name']!r} missing metric {metric!r}")
        c = cmp_metric(
            float(node_a["metrics"][metric]),
            float(node_b["metrics"][metric]),
            direction,
            float(noise.get(metric, 0.0)),
        )
        per_metric[metric] = c
        if c > 0:
            wins += 1
        elif c < 0:
            losses += 1

    if wins > 0 and losses == 0:
        return "dominate", per_metric
    if losses > 0 and wins == 0:
        return "dominated", per_metric
    if wins > 0 and losses > 0:
        return "trade-off", per_metric
    return "equal", per_metric


def parse_hard(spec: str) -> list[tuple[str, str, float]]:
    """Parse comma-separated constraints like 'precision>=0.85,cost_per_1k_usd<=4.0'."""
    constraints: list[tuple[str, str, float]] = []
    for raw_part in spec.split(","):
        part = raw_part.strip()
        if not part:
            continue
        matched = False
        for op in VALID_OPS:
            if op in part:
                metric, raw_val = part.split(op, 1)
                metric = metric.strip()
                if not metric:
                    raise ValueError(f"Missing metric name in constraint {part!r}")
                constraints.append((metric, op, float(raw_val.strip())))
                matched = True
                break
        if not matched:
            raise ValueError(
                f"Invalid constraint {part!r}; expected one of {', '.join(VALID_OPS)}"
            )
    return constraints


def passes_hard(node: dict[str, Any], constraints: list[tuple[str, str, float]]) -> bool:
    """Return True if node satisfies all hard constraints."""
    for metric, op, target in constraints:
        if metric not in node["metrics"] or node["metrics"][metric] is None:
            return False
        value = float(node["metrics"][metric])
        if op == ">=" and not (value >= target):
            return False
        if op == "<=" and not (value <= target):
            return False
        if op == ">" and not (value > target):
            return False
        if op == "<" and not (value < target):
            return False
    return True


def analyze_nodes(
    data: dict[str, Any], constraints: list[tuple[str, str, float]] | None = None
) -> dict[str, Any]:
    """Compute pairwise relations, Pareto frontier, and hard-constraint filtering."""
    directions: dict[str, str] = data["directions"]
    noise: dict[str, float] = data.get("noise", {})
    nodes: list[dict[str, Any]] = data["nodes"]
    constraints = constraints or []

    for node in nodes:
        for metric in directions:
            if metric not in node["metrics"]:
                raise ValueError(f"Node {node['name']!r} missing metric {metric!r}")

    names = [n["name"] for n in nodes]
    if len(names) != len(set(names)):
        raise ValueError("Node names must be unique")

    dominated_by: dict[str, list[str]] = {name: [] for name in names}
    pairwise: list[dict[str, Any]] = []

    for i, node_a in enumerate(nodes):
        for j, node_b in enumerate(nodes):
            if i >= j:
                continue
            rel, per = relation(node_a, node_b, directions, noise)
            if rel == "dominate":
                dominated_by[node_b["name"]].append(node_a["name"])
            elif rel == "dominated":
                dominated_by[node_a["name"]].append(node_b["name"])
            pairwise.append(
                {
                    "a": node_a["name"],
                    "b": node_b["name"],
                    "relation": rel,
                    "a_better": [m for m, c in per.items() if c > 0],
                    "b_better": [m for m, c in per.items() if c < 0],
                    "tied": [m for m, c in per.items() if c == 0],
                }
            )

    hard_pass = {
        node["name"]: passes_hard(node, constraints) for node in nodes
    }
    frontier = [name for name in names if not dominated_by[name]]
    dominated = [
        {"name": name, "dominated_by": dominated_by[name]}
        for name in names
        if dominated_by[name]
    ]
    constrained_frontier = [name for name in frontier if hard_pass[name]]

    return {
        "directions": directions,
        "noise": noise,
        "nodes": nodes,
        "pairwise": pairwise,
        "frontier": frontier,
        "dominated": dominated,
        "hard_constraints": [f"{m}{op}{v}" for m, op, v in constraints],
        "hard_pass": hard_pass,
        "constrained_frontier": constrained_frontier,
    }


def format_report(result: dict[str, Any]) -> str:
    """Format analysis dict as a readable plain-text report."""
    lines: list[str] = []
    directions = result["directions"]
    has_hard = bool(result["hard_constraints"])

    lines.append(f"=== Nodes ({len(result['nodes'])}) ===")
    for node in result["nodes"]:
        metrics_str = " ".join(f"{m}={node['metrics'][m]}" for m in directions)
        tag = ""
        if has_hard:
            tag = "  [HARD PASS]" if result["hard_pass"][node["name"]] else "  [HARD FAIL]"
        lines.append(f"  {node['name']}: {metrics_str}{tag}")

    lines.append(f"\n=== Pairwise Relations (noise: {result['noise']}) ===")
    for pair in result["pairwise"]:
        a, b, rel = pair["a"], pair["b"], pair["relation"]
        if rel == "dominate":
            lines.append(f"  {a} STRICT DOMINATE {b}")
        elif rel == "dominated":
            lines.append(f"  {b} STRICT DOMINATE {a}")
        elif rel == "trade-off":
            lines.append(
                f"  {a} vs {b}: TRADE-OFF "
                f"({a} better: {pair['a_better']} | {b} better: {pair['b_better']})"
            )
        else:
            lines.append(f"  {a} vs {b}: EQUAL (within noise)")

    lines.append("\n=== Pareto Frontier (non-dominated) ===")
    for name in result["frontier"]:
        lines.append(f"  * {name}")
    if result["dominated"]:
        lines.append("  --- Dominated ---")
        for item in result["dominated"]:
            lines.append(f"  - {item['name']} <- dominated by {item['dominated_by']}")

    if has_hard:
        spec = ", ".join(result["hard_constraints"])
        lines.append(f"\n=== Constrained Frontier ({spec}) ===")
        if result["constrained_frontier"]:
            for name in result["constrained_frontier"]:
                lines.append(f"  [OK] {name}")
        else:
            lines.append("  (none: no node is both non-dominated and satisfies hard constraints)")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compute pairwise dominance and Pareto frontier with noise tolerance."
    )
    parser.add_argument("nodes_json", help="Path to nodes JSON file")
    parser.add_argument(
        "--hard",
        default=None,
        help='Comma-separated hard constraints, e.g. "precision>=0.85,cost_per_1k_usd<=4.0"',
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of plain text",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.nodes_json, encoding="utf-8") as fh:
            data = json.load(fh)
        constraints = parse_hard(args.hard) if args.hard else []
        result = analyze_nodes(data, constraints)
    except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
