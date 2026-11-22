"""Kontrol af rammerne, ikke af elevernes matematiske løsninger."""
import ast
import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
RUNNERS = (
    "periodic_colouring.execute_periodic_colouring",
    "projects.sat.run_sudoku", "projects.sat.run_post_run",
    "projects.dimers.run_builder", "projects.dimers.run_search",
    "projects.lego_counting.run_count",
)


class FrameworkTests(unittest.TestCase):
    def test_sources_and_examples(self):
        for folder in ("course_support", "periodic_colouring", "projects"):
            for path in (ROOT / folder).rglob("*.py"):
                with self.subTest(path=path):
                    ast.parse(path.read_text(encoding="utf-8"))
            for path in (ROOT / folder).rglob("*.json"):
                with self.subTest(path=path):
                    json.loads(path.read_text(encoding="utf-8"))

    def test_help_entry_points(self):
        for module in RUNNERS:
            with self.subTest(module=module):
                help_result = subprocess.run(
                    [sys.executable, "-B", "-m", module, "--help"],
                    cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(help_result.returncode, 0, help_result.stderr)

    def test_unimplemented_is_not_reported_as_a_result(self):
        import contextlib
        import io
        from course_support.cli import run

        def unfinished(data):
            raise NotImplementedError("Testskabelon")

        stream = io.StringIO()
        with patch.object(sys, "argv", ["test"]), contextlib.redirect_stdout(stream):
            with self.assertRaises(SystemExit) as stopped:
                run(unfinished, ROOT / "projects/dimers/examples/small.json")
        self.assertEqual(stopped.exception.code, 2)
        self.assertIn("Elevopgave mangler:", stream.getvalue())

    def test_periodic_runner_blocks_loops_before_solver(self):
        import networkx as nx
        runner = importlib.import_module(RUNNERS[0])
        graph = nx.Graph()
        graph.add_edge((0, 0, 0, 1, 1, 1), (0, 0, 0, 1, 1, 1))
        with patch.object(runner, "create_periodic_graph", return_value=graph), \
             patch.object(runner, "colour_graph") as solver:
            with self.assertRaises(ValueError):
                runner.task({"period": [1, 1, 1], "directions": [[1, 1, 1]]})
            solver.assert_not_called()

    def test_periodic_table_keeps_brick_labels(self):
        import networkx as nx
        runner = importlib.import_module(RUNNERS[0])
        a, b = (0, 0, 0, 1, 1, 1), (1, 0, 0, 1, 1, 1)
        graph = nx.Graph([(a, b)])
        with patch.object(runner, "create_periodic_graph", return_value=graph), \
             patch.object(runner, "colour_graph", return_value=(2, {a: "red", b: "blue"})), \
             patch.object(runner, "verify_colouring", return_value=True):
            result = runner.task({"period": [2, 2, 2], "directions": [[1, 1, 1]]})
        self.assertEqual(result["table"][1],
                         {"root": [1, 0, 0], "direction": [1, 1, 1], "colour": "blue"})

    def test_part2_input_reaches_both_student_functions(self):
        runner = importlib.import_module("projects.sat.run_post_run")
        data = json.loads((ROOT / "projects/sat/examples/post_run_part2.json").read_text())
        plan = [[0, 1, 2]]  # Dummy: dette tester ledningsføringen, ikke en løsning.
        with patch.object(runner, "solve_post_run", return_value=plan) as solve, \
             patch.object(runner, "verify_plan", return_value=True) as verify:
            result = runner.task(data)
        solve.assert_called_once_with(**data)
        verify.assert_called_once_with(plan, **data)
        self.assertEqual(result["status"], "SAT")


if __name__ == "__main__":
    unittest.main()
