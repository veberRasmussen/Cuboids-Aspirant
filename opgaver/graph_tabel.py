import networkx as nx

from config import DIMENSION, Brick


def check_colouring(G: nx.Graph, colour_map: dict[Brick, str]) -> list[str]:
    """
    Kontrollér farvningen. Returnerer en liste af fejl (tom liste = alt OK).
    1) Alle knuder i grafen skal have en farve (og der må ikke være ekstra).
    2) Endepunkterne på hver kant skal have forskellig farve.
       Kanter over periodens rand er også kanter i grafen (π_L har foldet
       dem tilbage til periodecellen), så de er med i tjekket.
       En løkke har samme knude i begge ender og fejler derfor altid.
    """
    problems = []

    missing = set(G.nodes) - set(colour_map)
    extra = set(colour_map) - set(G.nodes)
    if missing:
        problems.append(f"{len(missing)} knuder mangler en farve, fx {next(iter(missing))}")
    if extra:
        problems.append(f"{len(extra)} farvede knuder findes ikke i grafen")

    for u, v in G.edges:
        if u not in colour_map or v not in colour_map:
            continue                      # allerede rapporteret ovenfor
        if colour_map[u] == colour_map[v]:
            kind = "løkke" if u == v else "kant"
            problems.append(f"{kind} {u} -- {v} har samme farve ({colour_map[u]})")

    return problems


def count_periodic_edges(G: nx.Graph) -> int:
    """Antal kanter, der indeholder mindst én kontakt over periodens rand."""
    return sum(
        1 for _, _, data in G.edges(data=True)
        if any(any(c != 0 for c in s) for s in data["translations"])
    )


def print_colour_table(G: nx.Graph, number: dict[Brick, int],
                       colour_map: dict[Brick, str]) -> bool:
    """
    Udskriv tabellen (nr | rod | retning | farve) med én række pr. knude,
    kontrollér farvningen og udskriv resultatet. Returnerer True hvis alt er OK.
    """
    rows = []
    for node in sorted(G.nodes, key=lambda n: number[n]):
        root = node[:DIMENSION]
        direction = node[DIMENSION:]
        rows.append((str(number[node]), str(root), str(direction),
                     colour_map.get(node, "MANGLER")))

    headers = ("Nr", "Rod", "Retning", "Farve")
    widths = [max(len(h), *(len(r[i]) for r in rows)) for i, h in enumerate(headers)]

    def line(cells):
        return " | ".join(c.ljust(w) for c, w in zip(cells, widths))

    print("\n" + line(headers))
    print("-+-".join("-" * w for w in widths))
    for row in rows:
        print(line(row))

    problems = check_colouring(G, colour_map)
    periodic = count_periodic_edges(G)

    print(f"\nKontrol: {len(rows)} rækker, {G.number_of_nodes()} knuder i grafen.")
    print(f"Kontrol: {G.number_of_edges()} kanter tjekket, heraf {periodic} "
          f"med kontakt over periodens rand.")
    if problems:
        print("FARVNINGEN ER IKKE LOVLIG:")
        for p in problems:
            print("  -", p)
        return False

    print("OK: alle knuder er med, og alle kanters endepunkter har forskellig farve.")
    return True