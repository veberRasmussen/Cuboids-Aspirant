"""Elevopgave: sammenlign egne solvere med PySAT på identiske CNF-input."""

from projects.sat.own_solver import Clauses


def compare_solvers(cases: list[dict], repeats: int, pysat_solver: str) -> list[dict]:
    """Returnér målerækker for begge egne metoder og den valgte PySAT-solver.

    Hver case indeholder name og clauses (se examples/solver_comparison.json).
    TODO: Kald solve_greedy_backtracking, solve_brute_force og PySAT.
    TODO: Kontrollér modeller med satisfies og sammenlign SAT/UNSAT-svar.
    TODO: Mål med time.perf_counter; hold CNF-dannelse uden for målingen,
          men medtag indlæsning og løsning ens for alle tre metoder.
    TODO: Gentag målinger og returnér JSON-egnede rækker med navn, metode,
          antal variable/klausuler, status og køretider i sekunder.
    Afbrudte eller uimplementerede kørsler må aldrig registreres som UNSAT.
    """
    raise NotImplementedError("Implementér sammenligningen af de tre solvere.")
