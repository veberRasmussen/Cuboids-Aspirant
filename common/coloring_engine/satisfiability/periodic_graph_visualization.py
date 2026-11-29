from periodic_colouring.periodic_graph_constructor import visualize_periodic_graph
from config import MY_DIRECTIONS
from config import CANONICAL_DIRECTION

graph, colour_map = visualize_periodic_graph(
    CANONICAL_DIRECTION[0], CANONICAL_DIRECTION[1], CANONICAL_DIRECTION[2],
    MY_DIRECTIONS,
    with_labels=True,
)