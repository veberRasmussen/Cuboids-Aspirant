# Del II — computerassisterede beviser

Start med fællesforløbet og arbejd derefter i den projektmappe, I får tildelt.
Opgavesættet beskriver matematikken. Her findes kun rammer, input og kørselsværktøjer.
Funktioner med `raise NotImplementedError(...)` er **elevopgaver**.
En sådan besked betyder ikke, at miljøet er forkert installeret.

## Kom i gang

Python 3.10 eller nyere. Fra repoets rod i en terminal:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s framework_tests -v
```

På macOS/Linux aktiveres miljøet med `source .venv/bin/activate`.
I PyCharm vælges projektets virtuelle miljø som interpreter og repoets rod som
working directory. Kør som **modul**, fx `periodic_colouring.execute_periodic_colouring`.

## Find jeres filer

| Forløb | Arbejdsmappe | Startkommando fra repoets rod |
| --- | --- | --- |
| Fælles: nedarvede farvninger | `periodic_colouring/` | `python -m periodic_colouring.execute_periodic_colouring` |
| SAT: Sudoku | `projects/sat/` | `python -m projects.sat.run_sudoku` |
| SAT: posteløb | `projects/sat/` | `python -m projects.sat.run_post_run` |
| SAT: bonus, egen solver | `projects/sat/` | `python -m projects.sat.run_solver_comparison` |
| Dimere: builder | `projects/dimers/` | `python -m projects.dimers.run_builder` |
| Dimere: vektorsøgning | `projects/dimers/` | `python -m projects.dimers.run_search` |
| LEGO: optælling | `projects/lego_counting/` | `python -m projects.lego_counting.run_count` |

Alle kommandoer understøtter `--help`, `--input fil.json` og `--output fil.json`.
Uden argumenter læses et lille eksempel fra den pågældende mappe.
Kørsler stopper indledningsvis ved den første manglende elevfunktion (exitkode 2).
De returnerer ikke opdigtede løsninger eller UNSAT, når noget ikke er implementeret.

Eksempel, når de relevante funktioner er udfyldt:

```powershell
python -m periodic_colouring.execute_periodic_colouring --output outputs/periodic.json
python -m projects.sat.run_post_run --input projects/sat/examples/post_run_part2.json --output outputs/post_run.json
python -m projects.dimers.run_search --input projects/dimers/examples/seven.json --output outputs/dimers.json
python -m projects.lego_counting.run_count --output outputs/lego.json
```

## Genbrug fra del I

Jeres builder kan kopieres fra jeres egen del-I-branch ind i den relevante
elevfil. Git skifter ikke automatisk mellem jeres forskellige implementeringer.
Brug `ASPIRANT.md` og de eksisterende `builders/`, `common/` og `execution/`
som reference. Frameworket ændrer ikke `ACTIVE_BUILDER` eller globale klodsindstillinger.

Bygninger bruger tupleformatet
`(rodkoordinater..., sidelængder...)`: i 3D `(x,y,z,dx,dy,dz)`.
Retninger og dimension gives eksplicit i de nye forløb.

Den eksisterende `graph_from_building` bruger global standarddimension via
`touch_type`; projekt 2 har derfor sin egen skabelon med eksplicit dimension.
Den eksisterende bygningsvisualisering understøtter kun 3D.
LEGO-fastgørelse er ikke det samme som repoets generelle fladekontakt.

## Kontrol og resultater

`framework_tests/` tester opsætning, input og kørselsværktøjer.
De tests løser ikke matematikopgaverne og beviser ikke jeres algoritmers korrekthed.
Hver projektmappe har en `checks.py`, hvor I selv skriver kontroller.

`outputs/` er til lokale resultater og er ignoreret af Git.
Kørselsværktøjet gemmer resultat og tid; gem også det anvendte input, softwareversion
og eventuelle seeds. Sammenlign ikke tider for forskellige input eller maskiner.

Branchen kan senere deles med eleverne uden at ændre `main`.
