"""Bonus: implementér to SAT-metoder uden at kalde en eksisterende solver."""

Clauses = list[list[int]]
Model = dict[int, bool]


def satisfies(clauses: Clauses, model: Model) -> bool:
    """Kontrollér CNF under en fuld tildeling. Nøgler er positive variabelnumre.

    p og -p er literaler for samme variabel og har modsatte sandhedsværdier.
    En tom klausulliste er sand; en tom klausul er falsk.
    """
    raise NotImplementedError("Implementér kontrollen af en sandhedstildeling.")


def solve_greedy_backtracking(clauses: Clauses) -> Model | None:
    """Vend én variabel ad gangen, grådigt efter antal opfyldte klausuler.

    Tilføj backtracking, så andre ændringer prøves, når søgningen sidder fast.
    Hint til udtømmende søgning: husk besøgte tildelinger og uprøvede ændringer;
    tillad også ændringer uden forbedring. Returnér kun None efter udtømmende
    søgning uden løsning. Et tidsstop eller lokalt optimum er ikke UNSAT.
    """
    raise NotImplementedError("Implementér grådig søgning med backtracking.")


def solve_brute_force(clauses: Clauses) -> Model | None:
    """Test iterativt alle 2**n tildelinger til de n forskellige variable.

    Variabelnumrene behøver ikke være fortløbende. Brug eventuelt
    itertools.product. Returnér en model eller None, hvis ingen findes.
    """
    raise NotImplementedError("Implementér brute-force-søgningen.")
