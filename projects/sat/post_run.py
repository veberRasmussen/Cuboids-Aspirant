def solve_post_run(
    teams: list[str], stations: list[str], rounds: int,
    required_counts: list[list[int]] | None = None,
    allow_repeat_meetings: bool = True,
) -> list[list[int]] | None:
    """Returnér plan[hold][runde] = postindeks (0-baseret), eller None ved UNSAT.

    Uden required_counts: del 1, højst ét hold pr. post og runde.
    Ellers: required_counts[post][runde] er det præcise antal hold.
    Ingen pauser i denne kontrakt. Hvert hold besøger hver post præcis én gang.
    False for allow_repeat_meetings betyder højst ét møde pr. holdpar.
    """
    raise NotImplementedError("Implementér posteløbets SAT-model i post_run.py.")


def verify_plan(plan, teams, stations, rounds, required_counts=None, allow_repeat_meetings=True) -> bool:
    """Kontrollér planen direkte, uden solver eller genbrug af CNF."""
    raise NotImplementedError("Implementér verify_plan.")
