from pathlib import Path
from course_support.cli import run
from projects.sat.sudoku import solve_sudoku, verify_sudoku


def task(data):
    """Løs en Sudoku og kontrollér løsningen."""
    solution = solve_sudoku(data["grid"])
    if solution is None:
        return {"status": "UNSAT"}
    if not verify_sudoku(data["grid"], solution):
        raise ValueError("Sudoku-løsningen bestod ikke kontrollen.")
    return {"status": "SAT", "grid": solution}


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "sudoku.json")
