import networkx as nx
from itertools import product
from config import BrickDirection, Brick, DIMENSION
from common.bricks.touching_bricks import touching_bricks


def create_periodic_graph(
    x_length: int, y_length: int, z_length: int,
    directions: set[BrickDirection],
) -> nx.Graph:
    """Knuder: (x,y,z,dx,dy,dz) i periodecellen. Bevar periodiske kontakter og løkker."""
    lengths = (x_length, y_length, z_length)

    def project(brick: Brick) -> Brick:
        # πL: reducér roden modulo perioden, behold retningen
        root, direction = brick[:DIMENSION], brick[DIMENSION:]
        wrapped = tuple(coord % length for coord, length in zip(root, lengths))
        return wrapped + direction

    graph = nx.Graph()

    # 1) Opret alle Lx·Ly·Lz·|D| knuder
    for root in product(range(x_length), range(y_length), range(z_length)):
        for direction in directions:
            graph.add_node(root + tuple(direction))

    # 2) For hver repræsentant b: find kontaktende klodser b' i det
    #    uendelige gitter og tilføj kanten mellem πL(b)=b og πL(b')
    for b in list(graph.nodes):
        for b_prime in touching_bricks(b, directions=directions):
            graph.add_edge(b, project(b_prime))  # kan give løkke -> bevares

    return graph