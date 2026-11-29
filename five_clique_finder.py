from periodic_colouring.periodic_graph_constructor import (
    visualize_periodic_graph,
    directions_for_2_by_1_bricks
)

n = 7

period_lengths = (2,) * n
directions = directions_for_2_by_1_bricks(n)

graph, colour_map = visualize_periodic_graph(
    period_lengths,
    directions,
    with_labels=False,
)