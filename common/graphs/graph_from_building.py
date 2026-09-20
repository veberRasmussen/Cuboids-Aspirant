import networkx as nx

from config import (
    Building,
    BrickDirection,
    MY_DIRECTIONS,
    DIMENSION,
)

from common.bricks.touching_bricks import touching_bricks


def graph_from_building(
        building: Building,
        directions: set[BrickDirection] = MY_DIRECTIONS,
        dimension: int = DIMENSION
) -> nx.Graph:
    """
    Construct the contact graph efficiently.

    Instead of testing every pair of bricks, generate only the possible
    touching positions around each brick.
    """

    graph = nx.Graph()

    bricks = set(building)

    graph.add_nodes_from(bricks)

    for brick in bricks:

        possible_touching_bricks = touching_bricks(
            brick=brick,
            dimension=dimension,
            directions=directions
        )

        for other in possible_touching_bricks:

            if other in bricks and other != brick:
                graph.add_edge(
                    brick,
                    other
                )

    return graph