import networkx as nx
from config import Building, ColourMap


def verify_colouring(graph: nx.Graph, colours: ColourMap) -> bool:
    """Kontrollér hele farvetabellen uafhængigt af farvningsværktøjet."""
    raise NotImplementedError("Implementér verify_colouring.")


def inherit_colouring(building: Building, period: tuple[int, ...], colours: ColourMap) -> ColourMap:
    """Overfør farver fra periodecellen til bygningen; retning indgår i nøglen."""
    raise NotImplementedError("Implementér inherit_colouring.")
