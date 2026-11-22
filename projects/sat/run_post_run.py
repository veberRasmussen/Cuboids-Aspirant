from pathlib import Path
from course_support.cli import run
from projects.sat.post_run import solve_post_run, verify_plan


def task(data):
    """Fordel hold på poster og kontrollér planen."""
    plan = solve_post_run(**data)
    if plan is None:
        return {"status": "UNSAT"}
    if not verify_plan(plan, **data):
        raise ValueError("Posteløbsplanen bestod ikke kontrollen.")
    return {"status": "SAT", "plan": plan,
            "teams": data["teams"], "stations": data["stations"]}


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "post_run_part1.json")
