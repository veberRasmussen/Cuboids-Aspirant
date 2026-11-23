# Projekt 1 — SAT

Begynd med `constraints.py` og læs de eksisterende funktioner i
`common/coloring_engine/satisfiability/`. Skriv derefter Sudoku-modellen og
posteløbsmodellen. Alle solver-kald og klausuler er elevopgaver.

- `sudoku.py`: løsning og uafhængig kontrol.
- `post_run.py`: løsning og kontrol af posteløbets to dele.
- `examples/`: input til de færdige kørselsindgange.
- `checks.py`: jeres egne små tests.
- `own_solver.py`: bonusopgavens grådige søgning med backtracking og brute force.
- `benchmark_solvers.py`: elevskabelon til kontrol og køretidssammenligning med PySAT.

## Bonus: egen SAT-solver

Udfyld funktionerne i `own_solver.py` og derefter `benchmark_solvers.py`.
Algoritmerne og målingerne er elevopgaver; kun kørselsindgangen er færdig:

```powershell
python -m projects.sat.run_solver_comparison --output outputs/sat_comparison.json
```

Input findes i `examples/solver_comparison.json`. Tilføj gradvist større
formler, fx fra graf-farvning eller posteløb, og brug identiske input til
alle tre metoder. Egne solvere returnerer en ordbog fra variabelnumre til
booleske værdier, eller `None` efter bevist UNSAT. PySATs model skal omsættes
til dette format, før den kontrolleres. Se hints i funktionernes docstrings.

En Sudoku er en liste med ni rækker; 0 betyder tomt.
En posteløbsplan er `plan[holdindeks][rundeindeks] = postindeks`, alle 0-baserede.
I del 2 er `required_counts[post][runde]` det præcise antal hold.
`allow_repeat_meetings=false` tillader højst ét møde for hvert holdpar.
Brug samme `IDPool` til alle variable i én model.

Returnér kun `None` efter et afsluttet UNSAT-svar. En uimplementeret funktion,
en fejl eller en afbrudt kørsel er ikke UNSAT. Pauser og ekstra regler kan I
senere tilføje ved at udvide både modellen, inputformatet og kontrolløren.
