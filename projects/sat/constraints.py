from pysat.formula import IDPool

# Del samme IDPool mellem alle dele af én model, så variable ikke kolliderer.
def exactly_one(variables: list[int]) -> list[list[int]]:
    """Returnér CNF-klausuler for præcis én sand variabel."""
    raise NotImplementedError("Implementér exactly_one i constraints.py.")
