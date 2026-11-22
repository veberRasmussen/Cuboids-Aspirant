import networkx as nx
from config import BrickDirection


def create_periodic_graph(
    x_length: int, y_length: int, z_length: int,
    directions: set[BrickDirection],
) -> nx.Graph:
    """Knuder: (x,y,z,dx,dy,dz) i periodecellen. Bevar periodiske kontakter og løkker."""
    raise NotImplementedError("Implementér create_periodic_graph i periodic_graph_constructor.py.")
