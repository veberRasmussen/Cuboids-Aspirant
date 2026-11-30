"""
Posteløb: fordeling af hold på poster med PySAT, inkl. klokkeslæt.

Ret kun i afsnittet INDSTILLINGER herunder.

Modellen: x(i, j, r) er sand, hvis hold i er på post j i runde r.
Alle runder starter samtidig, så klokkeslæt beregnes uden for SAT-løseren.
"""

# ===============================================================
# INDSTILLINGER  (ret her)
# ===============================================================
HOLD = [str(n) for n in range(1, 16)] #Husk at fx. (1,16) svarer til hold 1 til 15
POSTER = ["Tegn", "Isterning", "Marketplace", "Dans", "Musik"]

# --- Tid -------------------------------------------------------
STARTTID = "19:00"          # første post begynder
TRANSPORT_MIN = 3           # gennemsnitlig transporttid mellem poster (minutter)

# Udfyld PRÆCIS én af de to, og sæt den anden til None
POSTTID_MIN = 15            # fast tid pr. post (minutter)
SLUTTID = None              # eller: løbet skal være færdigt senest fx "12:00"

MINDSTE_POSTTID_MIN = 15    # bruges kun sammen med SLUTTID

# --- Kapacitet -------------------------------------------------
STANDARD_KAPACITET = 3      # hold pr. post pr. runde
KAPACITET = {}              # undtagelser, fx {"Bål": 3}
KRÆV_FULD_KAPACITET = False  # True: PRÆCIS så mange hold. False: HØJST så mange

# --- Runder ----------------------------------------------------
# 0 = ingen ventetid: antal runder = antal poster.
# 1, 2, ... = programmet må tilføje ekstra runder (ventetid), hvis det ellers er umuligt.
MAKS_EKSTRA_RUNDER = 0

# --- Modstandere -----------------------------------------------
# True: undgå så vidt muligt, at de samme hold mødes på flere poster.
UNDGÅ_GENTAGNE_MØDER = True
SØGETID_SEK = 60            # maks. søgetid efter en bedre fordeling

# --- Særlige regler (valgfrie) ---------------------------------
# Tomme lister [] betyder, at reglen IKKE bruges.
# Skriv kun noget mellem [ ] hvis du får brug for det.

# (hold, post, runde), None = alle.  Eksempel: [("Ræve", "Bål", 1)]
FORBUDT = []

# (post, runde), None = alle runder.  Eksempel: [("Bål", 4)]
LUKKET = []

# Ture, der tager længere end TRANSPORT_MIN. Holdet må så ikke gå direkte
# mellem de to poster. Eksempel: {("Kort", "Gåde"): 10}
LANGE_TURE = {}

# ===============================================================
# PROGRAM  (herfra behøver du ikke rette noget)
# ===============================================================
import threading
import time
from dataclasses import dataclass, replace
from itertools import combinations
from collections import Counter

from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose3


@dataclass
class Input:
    hold: list
    poster: list
    runder: int
    forbudt: list
    lukket: list
    transport: dict
    mellemrum: int
    standard_kapacitet: int
    kapacitet: dict
    fuld_kapacitet: bool


# ---------------- Tid ------------------------------------------
def til_minutter(klokken):
    t, m = klokken.split(":")
    t, m = int(t), int(m)
    if not (0 <= t < 24 and 0 <= m < 60):
        raise ValueError(f"Ugyldigt klokkeslæt: {klokken}")
    return 60 * t + m


def til_klokken(minutter):
    return f"{(minutter // 60) % 24:02d}:{minutter % 60:02d}"


def beregn_tider(runder):
    """Returnerer (posttid, liste af (start, slut) i minutter)."""
    if (POSTTID_MIN is None) == (SLUTTID is None):
        raise ValueError("Udfyld præcis én af POSTTID_MIN og SLUTTID")
    if TRANSPORT_MIN < 0:
        raise ValueError("TRANSPORT_MIN kan ikke være negativ")
    start = til_minutter(STARTTID)

    if POSTTID_MIN is not None:
        posttid = POSTTID_MIN
        if posttid <= 0:
            raise ValueError("POSTTID_MIN skal være over 0")
    else:
        til_rådighed = til_minutter(SLUTTID) - start - (runder - 1) * TRANSPORT_MIN
        posttid = til_rådighed // runder
        if posttid < max(1, MINDSTE_POSTTID_MIN):
            raise ValueError(f"Der er ikke tid nok til {runder} runder før {SLUTTID}")

    tider = []
    for r in range(runder):
        s = start + r * (posttid + TRANSPORT_MIN)
        tider.append((s, s + posttid))
    return posttid, tider


# ---------------- Hjælpefunktioner ------------------------------
def kap(inp, j):
    return inp.kapacitet.get(inp.poster[j], inp.standard_kapacitet)


def åbne_runder(inp, j):
    lukkede = set()
    for pn, rn in inp.lukket:
        if pn == inp.poster[j]:
            lukkede.update(range(inp.runder) if rn is None else [rn - 1])
    return [r for r in range(inp.runder) if r not in lukkede]


def valider_navne():
    if len(set(HOLD)) != len(HOLD) or len(set(POSTER)) != len(POSTER):
        raise ValueError("Holdnavne og postnavne skal være unikke")
    if not HOLD or not POSTER:
        raise ValueError("Der skal være mindst ét hold og én post")
    if STANDARD_KAPACITET < 1 or any(k < 1 for k in KAPACITET.values()):
        raise ValueError("Kapacitet skal være mindst 1 (brug LUKKET til at lukke en post)")
    nævnte = (list(KAPACITET) + [p for p, _ in LUKKET]
              + [p for _, p, _ in FORBUDT if p is not None]
              + [p for par in LANGE_TURE for p in par])
    for p in nævnte:
        if p not in POSTER:
            raise ValueError(f"Ukendt post: {p}")
    for h, _, _ in FORBUDT:
        if h is not None and h not in HOLD:
            raise ValueError(f"Ukendt hold: {h}")
    for r in [r for _, r in LUKKET] + [r for _, _, r in FORBUDT]:
        if r is not None and r < 1:
            raise ValueError(f"Ugyldig runde: {r}")


def kapacitetsproblemer(inp):
    """Hurtige tjek af, om matematikken går op."""
    h, p, t = len(inp.hold), len(inp.poster), inp.runder
    problemer = []
    for j in range(p):
        åbne = len(åbne_runder(inp, j))
        pladser = kap(inp, j) * åbne
        if pladser < h or (inp.fuld_kapacitet and pladser != h):
            krav = "præcis" if inp.fuld_kapacitet else "mindst"
            problemer.append(f"{inp.poster[j]}: {pladser} pladser i alt, "
                             f"men der skal være {krav} {h}")
    for r in range(t):
        pladser = sum(kap(inp, j) for j in range(p) if r in åbne_runder(inp, j))
        if t == p and pladser < h:
            problemer.append(f"Runde {r + 1}: kun plads til {pladser} af {h} hold")
        if inp.fuld_kapacitet and pladser > h:
            problemer.append(f"Runde {r + 1}: posterne kræver {pladser} hold, der er {h}")
    return problemer


def udvid_forbudt(inp):
    alle = list(inp.forbudt) + [(None, pn, rn) for pn, rn in inp.lukket]
    resultat = set()
    for hn, pn, rn in alle:
        hs = range(len(inp.hold)) if hn is None else [inp.hold.index(hn)]
        ps = range(len(inp.poster)) if pn is None else [inp.poster.index(pn)]
        rs = range(inp.runder) if rn is None else [rn - 1]
        resultat.update((i, j, r) for i in hs for j in ps for r in rs if r < inp.runder)
    return resultat


def uopnåelige_par(inp):
    par = set()
    for (a, b), tid in inp.transport.items():
        if tid > inp.mellemrum:
            i, j = inp.poster.index(a), inp.poster.index(b)
            par.update({(i, j), (j, i)})
    return par


# ---------------- SAT-kodning -----------------------------------
def byg_cnf(inp):
    H, P, R = range(len(inp.hold)), range(len(inp.poster)), range(inp.runder)
    pool = IDPool()
    x = lambda i, j, r: pool.id(("x", i, j, r))
    cnf = CNF()

    for i in H:
        for j in P:
            for r in R:
                x(i, j, r)

    # 1: højst én post pr. hold pr. runde
    # (når antal runder = antal poster, giver regel 3 automatisk præcis én)
    for i in H:
        for r in R:
            for j, j2 in combinations(P, 2):
                cnf.append([-x(i, j, r), -x(i, j2, r)])

    # 2: kapacitet pr. post pr. åben runde
    for j in P:
        k = kap(inp, j)
        for r in åbne_runder(inp, j):
            lits = [x(i, j, r) for i in H]
            if inp.fuld_kapacitet:
                enc = CardEnc.equals(lits=lits, bound=k, vpool=pool,
                                     encoding=EncType.seqcounter)
            elif k < len(lits):
                enc = CardEnc.atmost(lits=lits, bound=k, vpool=pool,
                                     encoding=EncType.seqcounter)
            else:
                continue
            cnf.extend(enc.clauses)

    # 3: hvert hold besøger hver post præcis én gang
    for i in H:
        for j in P:
            cnf.append([x(i, j, r) for r in R])
            for r, r2 in combinations(R, 2):
                cnf.append([-x(i, j, r), -x(i, j, r2)])

    # 4: forbudte kombinationer og lukkede poster
    for i, j, r in udvid_forbudt(inp):
        cnf.append([-x(i, j, r)])

    # 5: lange ture (også hen over ventetid, hvis turen kræver det)
    for a, b in uopnåelige_par(inp):
        tid = inp.transport.get((inp.poster[a], inp.poster[b]),
                                inp.transport.get((inp.poster[b], inp.poster[a])))
        posttid, tider = beregn_tider(inp.runder)
        for i in H:
            for r, r2 in combinations(R, 2):
                if tider[r2][0] - tider[r][1] < tid:
                    cnf.append([-x(i, a, r), -x(i, b, r2)])

    return cnf, pool


def begræns_gentagelser(inp, cnf, pool, maks):
    """Højst 'maks' møder ud over det første, talt over alle par af hold."""
    H, P, R = range(len(inp.hold)), range(len(inp.poster)), range(inp.runder)
    x = lambda i, j, r: pool.id(("x", i, j, r))
    gentagelser = []
    for i, k in combinations(H, 2):
        før = None                        # sand, hvis parret har mødtes tidligere
        for r in R:
            mødes = pool.id(("mødes", i, k, r))
            for j in P:
                cnf.append([-x(i, j, r), -x(k, j, r), mødes])
            nu = pool.id(("set", i, k, r))
            cnf.append([-mødes, nu])
            if før is not None:
                gentagelse = pool.id(("gentagelse", i, k, r))
                cnf.append([-før, nu])
                cnf.append([-før, -mødes, gentagelse])
                gentagelser.append(gentagelse)
            før = nu

    if maks == 0:
        for g in gentagelser:
            cnf.append([-g])
    elif maks < len(gentagelser):
        enc = CardEnc.atmost(lits=gentagelser, bound=maks, vpool=pool,
                             encoding=EncType.seqcounter)
        cnf.extend(enc.clauses)


def lås_første_runde(inp, cnf, pool):
    """Gør søgningen hurtigere. Kun gyldigt, når alle hold er helt ens,
    og posterne lige præcis fyldes: så er det ligegyldigt, hvem der starter hvor."""
    pladser = [kap(inp, j) for j in range(len(inp.poster))]
    if inp.forbudt or inp.lukket or sum(pladser) != len(inp.hold):
        return
    i = 0
    for j, antal in enumerate(pladser):
        for _ in range(antal):
            cnf.append([pool.id(("x", i, j, 0))])
            i += 1


def løs(inp, maks_gentagelser=None, tidsgrænse=None):
    """Returnerer (status, tilordninger). status: True = løsning fundet,
    False = umuligt, None = nåede ikke at finde svaret inden tidsgrænsen."""
    cnf, pool = byg_cnf(inp)
    lås_første_runde(inp, cnf, pool)
    if maks_gentagelser is not None:
        begræns_gentagelser(inp, cnf, pool, maks_gentagelser)

    with Glucose3(bootstrap_with=cnf.clauses) as solver:
        if tidsgrænse is None:
            status = solver.solve()
        else:
            ur = threading.Timer(tidsgrænse, solver.interrupt)
            ur.start()
            status = solver.solve_limited(expect_interrupt=True)
            ur.cancel()
        if not status:
            return status, None
        result = set()
        for lit in solver.get_model():
            nøgle = pool.obj(lit) if lit > 0 else None
            if nøgle is not None and nøgle[0] == "x":
                result.add(nøgle[1:])
        return True, result


def antal_gentagelser(tilordninger):
    """Antal møder ud over det første, talt over alle par af hold."""
    grupper = {}
    for i, j, r in tilordninger:
        grupper.setdefault((j, r), []).append(i)
    møder = Counter(par for g in grupper.values() for par in combinations(sorted(g), 2))
    return sum(n - 1 for n in møder.values())


def bland_modstandere(inp, tilordninger):
    """Søger trinvist efter færre gentagne møder, indtil tiden er gået."""
    slut = time.monotonic() + SØGETID_SEK
    bedste, antal = tilordninger, antal_gentagelser(tilordninger)
    while antal > 0:
        tilbage = slut - time.monotonic()
        if tilbage <= 0:
            return bedste, False
        status, ny = løs(inp, antal - 1, tilbage)
        if status is None:
            return bedste, False          # tiden gik
        if status is False:
            return bedste, True           # bevist: kan ikke gøres bedre
        bedste, antal = ny, antal_gentagelser(ny)
    return bedste, True


# ---------------- Kontrol uden SAT ------------------------------
def kontroller(inp, tilordninger, tider):
    H, P, R = range(len(inp.hold)), range(len(inp.poster)), range(inp.runder)
    fejl = []
    hold_runde = Counter((i, r) for i, j, r in tilordninger)
    post_runde = Counter((j, r) for i, j, r in tilordninger)
    hold_post = Counter((i, j) for i, j, r in tilordninger)

    for i in H:
        for r in R:
            n = hold_runde[(i, r)]
            if n > 1 or (inp.runder == len(inp.poster) and n != 1):
                fejl.append(f"{inp.hold[i]} har {n} poster i runde {r + 1}")
        for j in P:
            if hold_post[(i, j)] != 1:
                fejl.append(f"{inp.hold[i]} besøger {inp.poster[j]} {hold_post[(i, j)]} gange")
    for j in P:
        for r in åbne_runder(inp, j):
            n, k = post_runde[(j, r)], kap(inp, j)
            if n > k or (inp.fuld_kapacitet and n != k):
                fejl.append(f"{inp.poster[j]} har {n} hold i runde {r + 1}")
    for i, j, r in udvid_forbudt(inp) & tilordninger:
        fejl.append(f"Forbudt brugt: {inp.hold[i]} / {inp.poster[j]} / runde {r + 1}")
    for (a, b), tid in inp.transport.items():
        if tid <= inp.mellemrum:
            continue
        pa, pb = inp.poster.index(a), inp.poster.index(b)
        for i in H:
            ra = next(r for h, j, r in tilordninger if h == i and j == pa)
            rb = next(r for h, j, r in tilordninger if h == i and j == pb)
            først, sidst = sorted([ra, rb])
            if tider[sidst][0] - tider[først][1] < tid:
                fejl.append(f"{inp.hold[i]} kan ikke nå mellem {a} og {b}")
    return fejl


# ---------------- Visning ---------------------------------------
def print_tabel(inp, tilordninger, tider):
    felt = {}
    for i, j, r in tilordninger:
        felt.setdefault((r, j), []).append(i)
    rækker = [["Runde", "Tid"] + inp.poster]
    for r, (s, e) in enumerate(tider):
        celler = []
        for j in range(len(inp.poster)):
            if r not in åbne_runder(inp, j):
                celler.append("lukket")
            else:
                celler.append(", ".join(inp.hold[i] for i in sorted(felt.get((r, j), []))) or "-")
        rækker.append([str(r + 1), f"{til_klokken(s)}-{til_klokken(e)}"] + celler)

    bredder = [max(len(række[k]) for række in rækker) for k in range(len(rækker[0]))]
    for n, række in enumerate(rækker):
        print(" | ".join(c.ljust(b) for c, b in zip(række, bredder)))
        if n == 0:
            print("-+-".join("-" * b for b in bredder))


def print_ruter(inp, tilordninger, tider):
    akt = {(i, r): inp.poster[j] for i, j, r in tilordninger}
    print("\nRuter pr. hold:")
    for i, navn in enumerate(inp.hold):
        rute = [f"{til_klokken(s)} {akt.get((i, r), '(venter)')}"
                for r, (s, _) in enumerate(tider)]
        print(f"  {navn}: " + " -> ".join(rute))


def diagnose(inp):
    prøver = [
        ("uden lange ture", replace(inp, transport={})),
        ("uden forbud", replace(inp, forbudt=[])),
        ("uden lukkede poster", replace(inp, lukket=[])),
    ]
    print("Fejlfinding:")
    for tekst, variant in prøver:
        print(f"  {tekst}: {'LØSBAR' if løs(variant)[0] else 'stadig umulig'}")


# ---------------- Kørsel ----------------------------------------
def main():
    valider_navne()
    sidste = None
    for ekstra in range(MAKS_EKSTRA_RUNDER + 1):
        inp = Input(HOLD, POSTER, len(POSTER) + ekstra, FORBUDT, LUKKET, LANGE_TURE,
                    TRANSPORT_MIN, STANDARD_KAPACITET, KAPACITET, KRÆV_FULD_KAPACITET)
        posttid, tider = beregn_tider(inp.runder)
        problemer = kapacitetsproblemer(inp)
        tilordninger = None if problemer else løs(inp)[1]
        sidste = (inp, problemer)
        if tilordninger is None:
            continue

        optimal = False
        if UNDGÅ_GENTAGNE_MØDER:
            tilordninger, optimal = bland_modstandere(inp, tilordninger)

        print(f"{inp.runder} runder à {posttid} min. + {TRANSPORT_MIN} min. transport")
        print(f"Start {STARTTID}, forventet slut {til_klokken(tider[-1][1])}\n")
        print_tabel(inp, tilordninger, tider)
        print_ruter(inp, tilordninger, tider)
        n = antal_gentagelser(tilordninger)
        note = ""
        if n and UNDGÅ_GENTAGNE_MØDER:
            note = (" (færrest mulige)" if optimal
                    else " (bedste fundet inden for søgetiden)")
        print(f"\nGentagne møder mellem hold: {n}{note}")
        fejl = kontroller(inp, tilordninger, tider)
        print("\nKontrol OK" if not fejl else "\nKONTROL FEJLEDE:\n - " + "\n - ".join(fejl))
        return

    inp, problemer = sidste
    print("Ingen løsning med de givne indstillinger.")
    if problemer:
        print("\n".join(" - " + p for p in problemer))
    else:
        diagnose(inp)


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        print("Fejl i indstillingerne:", e)