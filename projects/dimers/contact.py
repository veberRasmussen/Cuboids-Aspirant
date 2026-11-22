import networkx as nx
from config import Brick, Building


def contact_type(first: Brick, second: Brick, dimension: int) -> str:
    """Returnér touching, overlapping eller nottouching; giv dimension eksplicit."""
    raise NotImplementedError("Implementér eller tilpas kontakt i n dimensioner.")


def contact_graph(building: Building, dimension: int) -> nx.Graph:
    """Knuder er klodstupler. Brug altid den angivne dimension i kontaktkontrollen."""
    raise NotImplementedError("Implementér contact_graph med eksplicit dimension.")
