import networkx as nx

from config import COLORS, Colouring
from common.coloring_engine.satisfiability.colour_graph import colour_graph


def has_loops(graph: nx.Graph) -> bool:
    """En graf med en løkke kan ikke farves lovligt."""
    return nx.number_of_selfloops(graph) > 0


def is_proper_colouring(graph: nx.Graph, colour_map: dict) -> bool:
    """Tjek at alle knuder er farvet, og at ingen kant har samme farve i begge ender."""
    if set(colour_map) != set(graph.nodes):
        return False
    return all(colour_map[u] != colour_map[v] for u, v in graph.edges)


def colour_periodic_graph(graph: nx.Graph) -> Colouring | None:
    """
    Farv grafen med færrest mulige farver.
    Returnerer (antal farver, {knude: farve}), eller None hvis grafen ikke
    kan farves (den har løkker). Ugyldigt input giver ValueError.
    """
    if not isinstance(graph, nx.Graph) or graph.is_directed():
        raise ValueError("Input skal være en urettet nx.Graph.")
    if graph.number_of_nodes() == 0:
        raise ValueError("Grafen har ingen knuder.")

    if has_loops(graph):
        print(f"Grafen har {nx.number_of_selfloops(graph)} løkker "
              f"og kan derfor ikke farves lovligt. Farvning springes over.")
        return None

    chromatic_number, colour_map = colour_graph(graph)

    if chromatic_number > len(COLORS):
        raise ValueError(f"Der skal bruges {chromatic_number} farver, "
                         f"men config.COLORS har kun {len(COLORS)}.")
    if not is_proper_colouring(graph, colour_map):
        raise RuntimeError("Farvningen er ikke lovlig. Noget er galt i SAT-delen.")

    return chromatic_number, colour_map