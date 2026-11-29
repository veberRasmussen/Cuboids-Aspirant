"""
Posteløb: fordeling af hold på poster med PySAT.

Modellen: x(i, j, r) er sand, hvis hold i er på post j i runde r.
j = antal poster betyder PAUSE (pseudopost uden kapacitet og uden "præcis én gang").

Regler:
  1. Hvert hold gør præcis én ting (post eller pause) i hver runde.
  2. Hver post har højst kap(j) hold pr. runde.
  3. Hvert hold besøger hver rigtig post præcis én gang.
  4. Forbudte kombinationer og lukkede poster.
  5. Transport: overgange mellem poster, der ikke kan nås mellem to runder, er forbudt.
"""
from dataclasses import dataclass, field, replace
from itertools import combinations
from collections import Counter

from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose3

PAUSE = "Pause"  # reserveret navn


# ---------------------------------------------------------------
# Input
# ---------------------------------------------------------------
@dataclass
class Input:
    hold: list
    poster: list
    runder: int
    forbudt: list = field(default_factory=list)    # (hold, post, runde), None = wildcard
    lukket: list = field(default_factory=list)     # (post, runde), runde 1-baseret, None = alle
    transport: dict = field(default_factory=dict)  # (post_a, post_b) -> minutter (symmetrisk)
    mellemrum: int = 0                             # minutter mellem to runder
    standard_kapacitet: int = 1                    # hold pr. post som standard
    kapacitet: dict = field(default_factory=dict)  # postnavn -> kapacitet (overskriver standard)


def kap(inp: Input, j: int) -> int:
    """Kapacitet for post med indeks j."""
    return inp.kapacitet.get(inp.poster[j], inp.standard_kapacitet)


def åbne_runder(inp: Input, j: int) -> list:
    """0-baserede runder, hvor post j ikke er lukket."""
    navn = inp.poster[j]
    lukkede = set()
    for pn, rn in inp.lukket:
        if pn == navn:
            if rn is None:
                lukkede.update(range(inp.runder))
            else:
                lukkede.add(rn - 1)
    return [r for r in range(inp.runder) if r not in lukkede]


def valider(inp: Input):
    h, p, t = len(inp.hold), len(inp.poster), inp.runder
    if len(set(inp.hold)) != h:
        raise ValueError("Holdnavne skal være unikke")
    if len(set(inp.poster)) != p:
        raise ValueError("Postnavne skal være unikke")
    if PAUSE in inp.poster:
        raise ValueError(f'"{PAUSE}" er reserveret og kan ikke bruges som postnavn')
    if t < p:
        raise ValueError(f"Antal runder ({t}) skal være mindst antal poster ({p})")
    for (a, b), tid in inp.transport.items():
        if a not in inp.poster or b not in inp.poster:
            raise ValueError(f"Ukendt post i transport: {a}, {b}")
        if tid < 0:
            raise ValueError("Transporttid kan ikke være negativ")
    for pn in inp.kapacitet:
        if pn not in inp.poster:
            raise ValueError(f"Ukendt post i kapacitet: {pn}")
    if inp.standard_kapacitet < 1 or any(k < 1 for k in inp.kapacitet.values()):
        raise ValueError("Kapacitet skal være mindst 1 (brug 'lukket' til at lukke en post)")
    # Kapaciteten er et krav: præcis kap(j) hold på posten i hver åben runde.
    # Hvert hold besøger posten præcis én gang, så antal besøg skal gå op.
    for j in range(p):
        åbne = len(åbne_runder(inp, j))
        if kap(inp, j) * åbne != h:
            raise ValueError(
                f"{inp.poster[j]}: kapacitet {kap(inp, j)} x {åbne} åbne runder = "
                f"{kap(inp, j) * åbne} besøg, men der er {h} hold, som hver skal besøge "
                f"posten præcis én gang. Justér kapacitet, runder eller lukkede runder.")

    # Hver runde: summen af kapaciteter på åbne poster må ikke overstige antal hold
    for r in range(t):
        behov = sum(kap(inp, j) for j in range(p) if r in åbne_runder(inp, j))
        if behov > h:
            raise ValueError(
                f"Runde {r + 1}: de åbne poster kræver {behov} hold, men der er kun {h}.")


def udvid_forbudt(inp: Input):
    """Sæt af (i, j, r), 0-baseret. j == len(poster) er pausen."""
    p = len(inp.poster)
    hold_idx = {n: i for i, n in enumerate(inp.hold)}
    post_idx = {n: j for j, n in enumerate(inp.poster)}
    post_idx[PAUSE] = p

    alle_forbud = list(inp.forbudt) + [(None, pn, rn) for pn, rn in inp.lukket]

    resultat = set()
    for hn, pn, rn in alle_forbud:
        if hn is not None and hn not in hold_idx:
            raise ValueError(f"Ukendt hold i forbud: {hn}")
        if pn is not None and pn not in post_idx:
            raise ValueError(f"Ukendt post i forbud/lukket: {pn}")
        if rn is not None and not (1 <= rn <= inp.runder):
            raise ValueError(f"Ugyldig runde: {rn}")
        hs = range(len(inp.hold)) if hn is None else [hold_idx[hn]]
        ps = range(p) if pn is None else [post_idx[pn]]   # wildcard = kun rigtige poster
        rs = range(inp.runder) if rn is None else [rn - 1]
        for i in hs:
            for j in ps:
                for r in rs:
                    resultat.add((i, j, r))
    return resultat


def uopnåelige_par(inp: Input):
    """Ordnede par (a, b) af post-indeks, som ikke kan nås mellem to runder."""
    post_idx = {n: j for j, n in enumerate(inp.poster)}
    par = set()
    for (a, b), tid in inp.transport.items():
        if tid > inp.mellemrum:
            par.add((post_idx[a], post_idx[b]))
            par.add((post_idx[b], post_idx[a]))
    return par


# ---------------------------------------------------------------
# Kodning
# ---------------------------------------------------------------
def byg_cnf(inp: Input):
    h, p, t = len(inp.hold), len(inp.poster), inp.runder
    pool = IDPool()
    x = lambda i, j, r: pool.id(("x", i, j, r))
    cnf = CNF()

    H, R = range(h), range(t)
    P = range(p)        # rigtige poster
    PP = range(p + 1)   # poster + pause (indeks p)

    # Reservér alle x-variable først, så hjælpevariable fra CardEnc ikke kolliderer
    for i in H:
        for j in PP:
            for r in R:
                x(i, j, r)

    # Regel 1: præcis én aktivitet pr. hold pr. runde
    for i in H:
        for r in R:
            cnf.append([x(i, j, r) for j in PP])
            for j, j2 in combinations(PP, 2):
                cnf.append([-x(i, j, r), -x(i, j2, r)])

    # Regel 2: hver rigtig post har PRÆCIS kap(j) hold i hver åben runde
    for j in P:
        k = kap(inp, j)
        for r in åbne_runder(inp, j):
            lits = [x(i, j, r) for i in H]
            if k == h:
                for l in lits:
                    cnf.append([l])
            elif k == 1:
                cnf.append(lits)                                  # mindst ét
                for i, i2 in combinations(H, 2):                  # højst ét
                    cnf.append([-x(i, j, r), -x(i2, j, r)])
            else:
                enc = CardEnc.equals(lits=lits, bound=k, vpool=pool,
                                     encoding=EncType.seqcounter)
                cnf.extend(enc.clauses)

    # Regel 3: hvert hold besøger hver rigtig post præcis én gang
    for i in H:
        for j in P:
            cnf.append([x(i, j, r) for r in R])
            for r, r2 in combinations(R, 2):
                cnf.append([-x(i, j, r), -x(i, j, r2)])

    # Regel 4: forbudte kombinationer og lukkede poster
    for (i, j, r) in udvid_forbudt(inp):
        cnf.append([-x(i, j, r)])

    # Regel 5: transport
    for (a, b) in uopnåelige_par(inp):
        for i in H:
            for r in range(t - 1):
                cnf.append([-x(i, a, r), -x(i, b, r + 1)])

    return cnf, pool


# ---------------------------------------------------------------
# Dekodning og visning
# ---------------------------------------------------------------
def dekod(model, pool):
    """Mængde af (i, j, r) for alle sande x-variable (hjælpevariable springes over)."""
    tilordninger = set()
    for lit in model:
        if lit > 0:
            nøgle = pool.obj(lit)
            if nøgle is not None and nøgle[0] == "x":
                _, i, j, r = nøgle
                tilordninger.add((i, j, r))
    return tilordninger


def print_tabel(inp: Input, tilordninger):
    """Rækker = runder, kolonner = poster + Pause, felter = holdnavne."""
    p = len(inp.poster)
    kolonner = inp.poster + [PAUSE]

    felt = {}
    for (i, j, r) in tilordninger:
        felt.setdefault((r, j), []).append(inp.hold[i])
    tekst = {k: ", ".join(sorted(v)) for k, v in felt.items()}

    rækkenavne = [f"Runde {r + 1}" for r in range(inp.runder)]
    b0 = max(len(n) for n in rækkenavne)
    bredder = [max([len(kn)] + [len(tekst.get((r, j), "-")) for r in range(inp.runder)])
               for j, kn in enumerate(kolonner)]

    def linje(celler):
        return " | ".join(c.center(b) for c, b in zip(celler, bredder))

    print(" " * b0 + " | " + linje(kolonner))
    print("-" * (b0 + 3 + sum(bredder) + 3 * (len(bredder) - 1)))
    for r in range(inp.runder):
        celler = [tekst.get((r, j), "-") for j in range(p + 1)]
        print(rækkenavne[r].ljust(b0) + " | " + linje(celler))


def print_ruter(inp: Input, tilordninger):
    """Hvert holds rute som én række."""
    p = len(inp.poster)
    akt = {(i, r): j for (i, j, r) in tilordninger}
    b = max(len(n) for n in inp.hold)
    print("\nRuter pr. hold:")
    for i, navn in enumerate(inp.hold):
        rute = [inp.poster[akt[(i, r)]] if akt[(i, r)] < p else PAUSE
                for r in range(inp.runder)]
        print(f"  {navn:<{b}}: " + " -> ".join(rute))


# ---------------------------------------------------------------
# Kontrol uden SAT
# ---------------------------------------------------------------
def kontroller(inp: Input, tilordninger):
    h, p, t = len(inp.hold), len(inp.poster), inp.runder
    fejl = []

    pr_hold_runde = Counter((i, r) for (i, j, r) in tilordninger)
    pr_post_runde = Counter((j, r) for (i, j, r) in tilordninger if j < p)
    pr_hold_post = Counter((i, j) for (i, j, r) in tilordninger if j < p)
    pauser_pr_hold = Counter(i for (i, j, r) in tilordninger if j == p)

    # Regel 1
    for i in range(h):
        for r in range(t):
            n = pr_hold_runde[(i, r)]
            if n != 1:
                fejl.append(f"{inp.hold[i]} har {n} aktiviteter i runde {r + 1} (skal være 1)")

    # Regel 2
    for j in range(p):
        åbne = set(åbne_runder(inp, j))
        for r in range(t):
            forventet = kap(inp, j) if r in åbne else 0
            if pr_post_runde[(j, r)] != forventet:
                fejl.append(f"{inp.poster[j]} har {pr_post_runde[(j, r)]} hold i runde {r + 1} "
                            f"(skal være præcis {forventet})")

    # Regel 3
    for i in range(h):
        for j in range(p):
            if pr_hold_post[(i, j)] != 1:
                fejl.append(f"{inp.hold[i]} besøger {inp.poster[j]} "
                            f"{pr_hold_post[(i, j)]} gange (skal være 1)")

    # Følgeregel: præcis t - p pauser pr. hold
    for i in range(h):
        if pauser_pr_hold[i] != t - p:
            fejl.append(f"{inp.hold[i]} har {pauser_pr_hold[i]} pauser (forventet {t - p})")

    # Regel 4
    for (i, j, r) in sorted(udvid_forbudt(inp) & tilordninger):
        navn = inp.poster[j] if j < p else PAUSE
        fejl.append(f"Forbudt/lukket brugt: {inp.hold[i]} / {navn} / runde {r + 1}")

    # Regel 5
    akt = {(i, r): j for (i, j, r) in tilordninger}
    uopn = uopnåelige_par(inp)
    for i in range(h):
        for r in range(t - 1):
            a, b = akt.get((i, r)), akt.get((i, r + 1))
            if a is not None and b is not None and (a, b) in uopn:
                fejl.append(f"{inp.hold[i]} kan ikke nå fra {inp.poster[a]} (runde {r + 1}) "
                            f"til {inp.poster[b]} (runde {r + 2})")

    return fejl


# ---------------------------------------------------------------
# Løsning og fejlfinding
# ---------------------------------------------------------------
def løs(inp: Input):
    """Returnerer tilordninger (sæt af (i, j, r)) eller None, hvis der ingen løsning er."""
    cnf, pool = byg_cnf(inp)
    with Glucose3(bootstrap_with=cnf.clauses) as solver:
        if solver.solve():
            return dekod(solver.get_model(), pool)
    return None


def diagnose(inp: Input):
    """Fjerner grupper af krav for at se, hvad der giver konflikten."""
    prøver = [
        ("uden transport", replace(inp, transport={})),
        ("uden forbudte hold/post/runde-kombinationer", replace(inp, forbudt=[])),
        ("uden transport og uden forbud", replace(inp, transport={}, forbudt=[])),
    ]
    print("\nFejlfinding (hvad sker der, hvis vi fjerner nogle krav?):")
    for tekst, variant in prøver:
        print(f"  {tekst}: {'LØSBAR' if løs(variant) else 'stadig umulig'}")
    print("  Er alle 'stadig umulig', ligger problemet i kapacitet/runder/lukkede poster.")
    print("  Ellers: løs kravet, som gør den løsbar (højere 'mellemrum', flere runder, "
          "færre ulovlige overgange).")


# ---------------------------------------------------------------
# Kørsel
# ---------------------------------------------------------------
if __name__ == "__main__":
    inp = Input(
        hold=["Ræve", "Ulve", "Ugler", "Ørne", "Bævere", "Egern"],
        poster=["Kort", "Knob", "Bål", "Gåde"],
        runder=6,
        forbudt=[("Ræve", "Bål", 1)],
        lukket=[("Bål", 4), ("Bål", 5), ("Bål", 6)],   # Bål er kun åben i runde 1-3
        transport={
            ("Kort", "Gåde"): 10,
            ("Knob", "Gåde"): 12,
        },
        mellemrum=5,
        standard_kapacitet=1,          # PRÆCIS dette antal hold pr. post i hver åben runde
        kapacitet={"Bål": 2},          # Bål: præcis 2 hold i hver åben runde (3 runder x 2 = 6 hold)
    )

    valider(inp)
    print("Ulovlige overgange:",
          sorted({(inp.poster[a], inp.poster[b]) for a, b in uopnåelige_par(inp) if a < b}))

    tilordninger = løs(inp)
    if tilordninger is None:
        print("Ingen løsning med de givne indstillinger.")
        diagnose(inp)
    else:
        print()
        print_tabel(inp, tilordninger)
        print_ruter(inp, tilordninger)

        fejl = kontroller(inp, tilordninger)
        print()
        if fejl:
            print("KONTROL FEJLEDE:")
            for f in fejl:
                print(" -", f)
        else:
            print("Kontrol OK: alle regler er overholdt (tjekket uden SAT).")