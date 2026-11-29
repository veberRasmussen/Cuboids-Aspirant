import itertools
import networkx as nx
import matplotlib.pyplot as plt
from opgaver.graph_colouring import colour_periodic_graph
from opgaver.graph_tabel import print_colour_table
from config import DIMENSION, BrickDirection, Brick

from common.bricks.touching_bricks import touching_bricks
from opgaver.building_comparison import compare_building_class


def create_periodic_graph(
    x_length: int, y_length: int, z_length: int,
    directions: set[BrickDirection],
) -> nx.Graph:
    """Knuder: (x,y,z,dx,dy,dz) i periodecellen. Bevar periodiske kontakter og løkker."""
    L = (x_length, y_length, z_length)
    G = nx.Graph()

    # 1) Alle Lx*Ly*Lz*|D| repræsentanter i periodecellen
    for root in itertools.product(*map(range, L)):
        for d in directions:
            G.add_node(root + d)

    # 2) Kontakter i det uendelige gitter, foldet tilbage til periodecellen
    for u in list(G.nodes):
        for nb in touching_bricks(u, DIMENSION, directions):
            v = tuple(r % n for r, n in zip(nb, L)) + nb[DIMENSION:]   # π_L(nb)
            s = tuple(r // n for r, n in zip(nb, L))                   # cellekopi
            # samme kontakt set fra begge sider: (u,v,s) == (v,u,-s)
            u2, v2, s2 = min((u, v, s), (v, u, tuple(-c for c in s)))
            if not G.has_edge(u2, v2):
                G.add_edge(u2, v2, translations=set())
            G[u2][v2]["translations"].add(s2)

    # 3) Antal forskellige kontakter pr. kant
    for _, _, data in G.edges(data=True):
        data["multiplicity"] = len(data["translations"])

    return G


def print_summary(G: nx.Graph) -> dict[Brick, int]:
    """Udskriv antal knuder og kanter. Returnerer knude -> nummer."""
    nodes = sorted(G.nodes)
    number = {node: i for i, node in enumerate(nodes)}

    print(f"Antal knuder: {G.number_of_nodes()}")
    print(f"Antal kanter: {G.number_of_edges()} "
          f"(heraf {nx.number_of_selfloops(G)} løkker)")

    print("\nKnuder (nr: brick):")
    for node in nodes:
        print(f"  {number[node]}: {node}")

    print("\nKanter (u -- v, antal periodiske kontakter):")
    edges = sorted(G.edges(data=True), key=lambda e: (number[e[0]], number[e[1]]))
    for u, v, data in edges:
        loop = "  [løkke]" if u == v else ""
        print(f"  {number[u]} -- {number[v]}  x{data['multiplicity']}{loop}")

    return number


def draw_graph(G: nx.Graph, number: dict[Brick, int], lengths,
               colour_map: dict | None = None) -> None:
    """Tegn grafen med nummererede knuder. Farv knuderne, hvis colour_map er givet."""
    pos = nx.spring_layout(G, seed=1)
    fig, ax = plt.subplots(figsize=(9, 9))

    if colour_map is None:
        node_colours = "lightsteelblue"
        title_extra = " (ikke farvet)"
    else:
        node_colours = [colour_map[n] for n in G.nodes]   # samme rækkefølge som tegningen
        title_extra = f", {len(set(colour_map.values()))} farver"

    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=450,
                           node_color=node_colours, edgecolors="black")
    nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.6)
    nx.draw_networkx_labels(G, pos, labels=number, font_size=8, ax=ax)
    ax.set_title(f"Periodisk kontaktgraf, L={lengths}: "
                 f"{G.number_of_nodes()} knuder, {G.number_of_edges()} kanter{title_extra}")
    ax.axis("off")
    plt.tight_layout()
    plt.show()


"Den bygger grafen, udskriver mængde kanter og knuder og tegner graffen"

if __name__ == "__main__":
    import sys
    from config import MY_DIRECTIONS

    # Brug: python periodic_graph_constructor.py [Lx Ly Lz]   (standard: 2 2 2)
    lengths = tuple(int(a) for a in sys.argv[1:4]) if len(sys.argv) >= 4 else (2, 2, 2)

    graph = create_periodic_graph(*lengths, MY_DIRECTIONS)
    number = print_summary(graph)

    colouring = colour_periodic_graph(graph)
    if colouring is None:
        draw_graph(graph, number, lengths)
    else:
        chromatic_number, colour_map = colouring
        print(f"\nGrafen er farvet lovligt med {chromatic_number} farver.")
        print_colour_table(graph, number, colour_map)
        compare_building_class(lengths, colour_map, MY_DIRECTIONS)     # NY LINJE
        draw_graph(graph, number, lengths, colour_map)