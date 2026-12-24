import json
import os
import subprocess
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
sys.path.insert(0, SCRIPTS_DIR)

import pareto_check as pc  # noqa: E402


class TestParetoCheck(unittest.TestCase):
    def test_cmp_metric_max_and_min_with_noise(self):
        self.assertEqual(pc.cmp_metric(0.86, 0.85, "max", 0.02), 0)
        self.assertEqual(pc.cmp_metric(0.89, 0.85, "max", 0.02), 1)
        self.assertEqual(pc.cmp_metric(0.81, 0.85, "max", 0.02), -1)

        self.assertEqual(pc.cmp_metric(1.9, 2.0, "min", 0.15), 0)
        self.assertEqual(pc.cmp_metric(1.5, 2.0, "min", 0.15), 1)
        self.assertEqual(pc.cmp_metric(2.5, 2.0, "min", 0.15), -1)

    def test_four_wins_one_loss_is_tradeoff_not_dominate(self):
        directions = {"m1": "max", "m2": "max", "m3": "max", "m4": "max", "m5": "min"}
        noise = {k: 0.0 for k in directions}
        a = {"name": "a", "metrics": {"m1": 0.9, "m2": 0.9, "m3": 0.9, "m4": 0.9, "m5": 2.0}}
        b = {"name": "b", "metrics": {"m1": 0.8, "m2": 0.8, "m3": 0.8, "m4": 0.8, "m5": 1.0}}
        rel, per = pc.relation(a, b, directions, noise)
        self.assertEqual(rel, "trade-off")
        self.assertEqual(sum(1 for v in per.values() if v > 0), 4)
        self.assertEqual(sum(1 for v in per.values() if v < 0), 1)

    def test_zero_loss_cost_reduction_strictly_dominates(self):
        directions = {"precision": "max", "recall": "max", "cost": "min"}
        noise = {"precision": 0.01, "recall": 0.02, "cost": 0.1}
        strong = {"name": "strong", "metrics": {"precision": 0.88, "recall": 0.85, "cost": 4.8}}
        cascade = {"name": "cascade", "metrics": {"precision": 0.875, "recall": 0.84, "cost": 1.9}}
        rel, _ = pc.relation(cascade, strong, directions, noise)
        self.assertEqual(rel, "dominate")

    def test_equal_within_noise(self):
        directions = {"p": "max", "cost": "min"}
        noise = {"p": 0.02, "cost": 0.2}
        a = {"name": "a", "metrics": {"p": 0.85, "cost": 2.0}}
        b = {"name": "b", "metrics": {"p": 0.86, "cost": 2.1}}
        rel, _ = pc.relation(a, b, directions, noise)
        self.assertEqual(rel, "equal")

    def test_parse_and_passes_hard(self):
        constraints = pc.parse_hard("precision>=0.85,cost<=4.0,recall>0.7,latency<1000")
        good = {"metrics": {"precision": 0.85, "cost": 4.0, "recall": 0.71, "latency": 999}}
        bad = {"metrics": {"precision": 0.85, "cost": 4.0, "recall": 0.70, "latency": 999}}
        self.assertTrue(pc.passes_hard(good, constraints))
        self.assertFalse(pc.passes_hard(bad, constraints))

    def test_cli_example_text_and_json(self):
        example = os.path.join(REPO_ROOT, "examples", "routing-nodes.json")
        script = os.path.join(SCRIPTS_DIR, "pareto_check.py")

        text_proc = subprocess.run(
            [sys.executable, script, example, "--hard", "precision>=0.85,cost_per_1k_usd<=4.0"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("STRICT DOMINATE", text_proc.stdout)
        self.assertIn("TRADE-OFF", text_proc.stdout)
        self.assertIn("[OK] cascade-fast-to-strong", text_proc.stdout)
        self.assertIn("[OK] cascade-vote-margin", text_proc.stdout)

        json_proc = subprocess.run(
            [
                sys.executable,
                script,
                example,
                "--hard",
                "precision>=0.85,cost_per_1k_usd<=4.0",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(json_proc.stdout)
        self.assertEqual(
            payload["frontier"],
            ["prompt-v2+fewshot", "cascade-fast-to-strong", "cascade-vote-margin"],
        )
        self.assertEqual(
            payload["constrained_frontier"],
            ["cascade-fast-to-strong", "cascade-vote-margin"],
        )
        dominated_names = [item["name"] for item in payload["dominated"]]
        self.assertIn("baseline(strong-v1)", dominated_names)
        self.assertIn("prompt-v2", dominated_names)

    def test_cli_without_hard_constraints(self):
        example = os.path.join(REPO_ROOT, "examples", "routing-nodes.json")
        script = os.path.join(SCRIPTS_DIR, "pareto_check.py")
        proc = subprocess.run(
            [sys.executable, script, example],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertNotIn("Constrained Frontier", proc.stdout)
        self.assertIn("* prompt-v2+fewshot", proc.stdout)


if __name__ == "__main__":
    unittest.main()
