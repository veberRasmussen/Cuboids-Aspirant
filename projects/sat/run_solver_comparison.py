from pathlib import Path

from course_support.cli import run
from projects.sat.benchmark_solvers import compare_solvers


def task(data):
    return {"measurements": compare_solvers(
        data["cases"], data["repeats"], data["pysat_solver"]
    )}


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "solver_comparison.json")
