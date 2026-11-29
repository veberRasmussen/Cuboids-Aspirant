import random
import networkx as nx

from config import (DIMENSION, DEFAULT_GRID_SIZE, DEFAULT_NUM_BRICKS,
                    Brick, Building, BrickDirection)
from common.bricks.touching_bricks import touching_bricks
from common.bricks.overlapping_bricks import overlapping_bricks
from common.coloring_engine.satisfiability.colour_graph import colour_graph


def random_building(num_bricks: int, grid_size: int,
                    directions: set[BrickDirection],
                    rng: random.Random, max_tries: int = 10_000) -> Building:
    """Tilfældig bygning: klodser uden overlap, rødder i [0, grid_size)^3."""
    dirs = sorted(directions)
    building: Building = set()
    tries = 0
    while len(building) < num_bricks and tries < max_tries:
        tries += 1
        root = tuple(rng.randrange(grid_size) for _ in range(DIMENSION))
        brick = root + rng.choice(dirs)
        # ingen eksisterende klods må overlappe den nye
        if building & overlapping_bricks(brick, DIMENSION, directions):
            continue
        building.add(brick)
    return building


def building_graph(building: Building,
                   directions: set[BrickDirection]) -> nx.Graph:
    """Kontaktgraf for bygningen: knuder = klodser, kanter = fladekontakt."""
    G = nx.Graph()
    G.add_nodes_from(building)
    for brick in building:
        for nb in touching_bricks(brick, DIMENSION, directions):
            if nb in building:
                G.add_edge(brick, nb)
    return G


def inherit_colouring(building: Building, lengths: tuple[int, ...],
                      colour_map: dict[Brick, str]) -> dict[Brick, str]:
    """Overfør tabellen til bygningen: farven for b er tabelfarven for π_L(b)."""
    inherited = {}
    for brick in building:
        folded = (tuple(r % n for r, n in zip(brick[:DIMENSION], lengths))
                  + brick[DIMENSION:])
        inherited[brick] = colour_map[folded]      # KeyError hvis rækken mangler
    return inherited


def is_proper(G: nx.Graph, colouring: dict[Brick, str]) -> bool:
    return all(colouring[u] != colouring[v] for u, v in G.edges)


def compare_building(building: Building, lengths: tuple[int, ...],
                     colour_map: dict[Brick, str],
                     directions: set[BrickDirection]) -> dict:
    """Nedarvet antal farver og kromatisk tal for én bygning."""
    G = building_graph(building, directions)
    inherited = inherit_colouring(building, lengths, colour_map)
    chromatic_number, _ = colour_graph(G)
    return {
        "bricks": len(building),
        "edges": G.number_of_edges(),
        "inherited": len(set(inherited.values())),
        "chromatic": chromatic_number,
        "proper": is_proper(G, inherited),
    }


def compare_building_class(lengths: tuple[int, ...],
                           colour_map: dict[Brick, str],
                           directions: set[BrickDirection],
                           num_buildings: int = 10,
                           num_bricks: int = DEFAULT_NUM_BRICKS,
                           grid_size: int = DEFAULT_GRID_SIZE,
                           seed: int = 0) -> list[dict]:
    """Sammenlign for en klasse af tilfældige bygninger og udskriv en tabel."""
    rng = random.Random(seed)
    results = []

    print(f"\nBygningsklasse: {num_buildings} tilfældige bygninger, "
          f"op til {num_bricks} klodser, rødder i [0,{grid_size})^3")
    header = ("Nr", "Klodser", "Kanter", "Nedarvet", "Kromatisk", "Forskel", "Lovlig")
    print(" | ".join(f"{h:>9}" for h in header))

    for i in range(num_buildings):
        building = random_building(num_bricks, grid_size, directions, rng)
        r = compare_building(building, lengths, colour_map, directions)
        r["difference"] = r["inherited"] - r["chromatic"]
        results.append(r)
        row = (i, r["bricks"], r["edges"], r["inherited"], r["chromatic"],
               r["difference"], "ja" if r["proper"] else "NEJ")
        print(" | ".join(f"{str(c):>9}" for c in row))

    n = len(results)
    equal = sum(r["difference"] == 0 for r in results)
    print(f"\nGennemsnit nedarvet:   {sum(r['inherited'] for r in results) / n:.2f}")
    print(f"Gennemsnit kromatisk:  {sum(r['chromatic'] for r in results) / n:.2f}")
    print(f"Største forskel:       {max(r['difference'] for r in results)}")
    print(f"Nedarvet = kromatisk i {equal} af {n} bygninger.")
    if not all(r["proper"] for r in results):
        print("ADVARSEL: mindst én nedarvet farvning er ikke lovlig.")
    return results