from itertools import combinations
from pysat.solvers import Solver


"De 3 hjælpefunktion"

"Laver en standard klausul hvor det gælder at mindst 1 værdi er sand)"
def at_least_one(lits):
    return [list(lits)]

"For hver klausul laver den klausuler der siger at eks. (-1, -2) altså at mindst 1 (af par af 2) ikke er sand."
"Det betyder at højest 1 er sand"
def at_most_one(lits):
    return [[-a, -b] for a, b in combinations(lits, 2)]

"Bruger at_least_one og at_most_one hvilket betyder at præcis 1 er sand"
def exactly_one(lits):
    return at_least_one(lits) + at_most_one(lits)



"Den laver række, søjle, ciffer om til et tal mellem 1 og 729 med formlen nedenfor"
"Fordi man kun kan få et vilkårligt tal på 1 måde kan den omsætte tallet til det rigtige felt og tal"
def v(r, c, d):
    """Variabel for 'felt (r,c) indeholder ciffer d'. Alle tal går fra 1 til 9."""
    return 81 * (r - 1) + 9 * (c - 1) + d

R = range(1, 10)


"Regler"

"Laver den funktion, der bygger alle klausuler, givens er tal der er givet på forhånd"
def sudoku_clauses(givens):
    """givens: liste af (r, c, d)."""
    cl = []
    "Præcis ét ciffer i hvert felt"
    for r in R:
        for c in R:
            cl += exactly_one([v(r, c, d) for d in R])
    "Præcis én forekomst af hvert ciffer i hver række"
    for r in R:
        for d in R:
            cl += exactly_one([v(r, c, d) for c in R])
    "Præcis en forekomst af hvert ciffer i hver søjle"
    for c in R:
        for d in R:
            cl += exactly_one([v(r, c, d) for r in R])
    "Præcis en forekomst af hver ciffer i hver 3x3-blok"
    for br in range(3):
        for bc in range(3):
            for d in R:
                cl += exactly_one([v(3*br + i, 3*bc + j, d)
                                   for i in (1, 2, 3) for j in (1, 2, 3)])
    "Givne cifre skrivess som enhedsklausuler"
    for r, c, d in givens:
        cl.append([v(r, c, d)])
    return cl

"Laver tekst om til givne cifre som ovenfor skrives som enhedsklausuler"
def parse(puzzle):
    """deler teksten op i 9 linjer, og springer tomme felter (markeret med 0 eller .) over"""
    rows = puzzle.split()
    return [(r + 1, c + 1, int(ch))
            for r, row in enumerate(rows)
            for c, ch in enumerate(row) if ch not in ".0"]

"Bruger alle de ovenstående regler og løser sodukuen"
def solve(puzzle):
    clauses = sudoku_clauses(parse(puzzle))
    with Solver(bootstrap_with=clauses) as s:
        if not s.solve():
            return None, len(clauses)
        true = {l for l in s.get_model() if l > 0}
    grid = [[next(d for d in R if v(r, c, d) in true) for c in R] for r in R]
    return grid, len(clauses)

"Sodukuen skrevet med tal og tegn"
puzzle = """
8.14.....
97.....6.
......5..
....5....
....37...
.82....5.
34......8
.958..3.1
7........
"""


grid, n = solve(puzzle)
print("klausuler:", n)
for row in grid:
    print(*row)

"Tjek at løsningen er lovlig"
full = set(range(1, 10))
assert all(set(row) == full for row in grid)
assert all(set(grid[r][c] for r in range(9)) == full for c in range(9))
assert all(set(grid[3*a + i][3*b + j] for i in range(3) for j in range(3)) == full
           for a in range(3) for b in range(3))
print("Løsningen er gyldig")




