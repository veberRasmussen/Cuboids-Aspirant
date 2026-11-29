import colorsys
import itertools

import matplotlib.pyplot as plt
import networkx as nx

from common.bricks.touching_bricks import touching_bricks
from common.coloring_engine.satisfiability.colour_graph import colour_graph
import config
from config import BrickDirection, ColourMap


def brick_to_position_vector(
    brick: tuple[int, ...],
    point: tuple[int, ...],
) -> tuple[int, ...]:
    """Encode a brick's position relative to a common point.

    For each dimension k:
      -1: the brick's interval is on the negative side of point[k]
          (point[k] is the interval's upper endpoint),
       0: point[k] lies strictly inside the interval,
       1: the brick's interval is on the positive side of point[k]
          (point[k] is the interval's lower endpoint).

    The point must belong to the closed interval of the brick in every
    dimension. A brick is represented by its lower corner followed by its
    side lengths: (x_1, ..., x_n, d_1, ..., d_n).
    """

    dimension = len(point)
    if dimension == 0 or len(brick) != 2 * dimension:
        raise ValueError(
            "A brick must contain n coordinates and n side lengths, "
            "and point must contain n coordinates."
        )

    vector = []
    for k in range(dimension):
        lower = brick[k]
        upper = lower + brick[dimension + k]
        coordinate = point[k]

        if brick[dimension + k] <= 0:
            raise ValueError("All brick side lengths must be positive.")
        if not lower <= coordinate <= upper:
            raise ValueError(
                f"The point is outside the brick's interval in dimension {k}."
            )

        if coordinate == upper:
            vector.append(-1)
        elif coordinate == lower:
            vector.append(1)
        else:
            vector.append(0)

    return tuple(vector)


def _validate_position_vector(vector: tuple[int, ...]) -> None:
    if not vector:
        raise ValueError("Position vectors must have at least one dimension.")
    if any(type(value) is not int or value not in (-1, 0, 1) for value in vector):
        raise ValueError("Position-vector entries must be -1, 0 or 1.")


def vectors_are_adjacent(
    first: tuple[int, ...],
    second: tuple[int, ...],
) -> bool:
    """Return whether two position vectors describe touching bricks.

    Two bricks touch at the common point precisely when their vectors are
    separated in exactly one dimension: first[k] * second[k] == -1.
    Having no such dimension means their interiors overlap around the point;
    having two or more means they are separated in multiple dimensions.
    """

    _validate_position_vector(first)
    _validate_position_vector(second)
    if len(first) != len(second):
        raise ValueError("Position vectors must have the same dimension.")

    separating_dimensions = sum(
        first_value * second_value == -1
        for first_value, second_value in zip(first, second)
    )
    return separating_dimensions == 1


def vectors_form_clique(
    vectors: list[tuple[int, ...]] | tuple[tuple[int, ...], ...],
    clique_size: int = 5,
) -> bool:
    """Return whether the supplied position vectors form a clique.

    All vectors must be relative to the same common point. Every pair must
    describe touching bricks, meaning exactly one coordinate has product -1.

    This is specialized to 2 x 1^(n-1) bricks: because only one side length
    is 2, an integer common point can be strictly inside at most one interval
    of any one brick. Therefore, each vector may contain at most one zero.
    By default, this checks for a 5-clique.
    """

    if clique_size < 2:
        raise ValueError("clique_size must be at least 2.")
    if len(vectors) != clique_size:
        return False

    for vector in vectors:
        _validate_position_vector(vector)
        if vector.count(0) > 1:
            return False

    dimensions = {len(vector) for vector in vectors}
    if len(dimensions) != 1:
        raise ValueError("All position vectors must have the same dimension.")

    return all(
        vectors_are_adjacent(first, second)
        for first, second in itertools.combinations(vectors, 2)
    )


def directions_for_2_by_1_bricks(dimension: int) -> set[BrickDirection]:
    """Return all orientations of a 2 x 1^(n-1) brick in ``dimension`` dimensions.

    Each direction has exactly one side of length 2 and all remaining sides
    of length 1. For example, dimension=3 gives {(2, 1, 1), (1, 2, 1),
    (1, 1, 2)}.
    """

    if not isinstance(dimension, int) or isinstance(dimension, bool) or dimension < 1:
        raise ValueError("dimension must be a positive integer.")

    return {
        tuple(2 if axis == long_axis else 1 for axis in range(dimension))
        for long_axis in range(dimension)
    }


def periodic_representative(
    brick: tuple[int, ...],
    period_lengths: tuple[int, ...],
) -> tuple[int, ...]:
    """Project an n-dimensional brick into its periodic cell.

    A brick is encoded as ``(x_1, ..., x_n, d_1, ..., d_n)``. Only its
    position coordinates are reduced modulo the period lengths; its side
    lengths (orientation) are preserved.
    """

    dimension = len(period_lengths)
    if dimension == 0 or len(brick) != 2 * dimension:
        raise ValueError(
            "A brick must contain n coordinates and n side lengths, "
            "matching the n period lengths."
        )
    if any(
        not isinstance(length, int) or isinstance(length, bool) or length <= 0
        for length in period_lengths
    ):
        raise ValueError("All period lengths must be positive integers.")

    positions = brick[:dimension]
    side_lengths = brick[dimension:]

    return tuple(
        position % period
        for position, period in zip(positions, period_lengths)
    ) + tuple(side_lengths)


def create_periodic_graph(
    period_lengths: tuple[int, ...],
    directions: set[BrickDirection],
) -> nx.Graph:
    """Construct the contact graph of an n-dimensional periodic grid.

    Each representative is ``(x_1, ..., x_n, d_1, ..., d_n)``, where
    ``0 <= x_k < period_lengths[k]`` and ``(d_1, ..., d_n)`` belongs to
    ``directions``.

    For every representative ``b``, contacts are generated in the infinite
    n-dimensional grid. Each endpoint is projected with pi_L before its edge
    is added. Self-loops are intentionally retained.
    """

    dimension = len(period_lengths)
    if dimension == 0:
        raise ValueError("period_lengths must contain at least one dimension.")
    if any(
        not isinstance(length, int) or isinstance(length, bool) or length <= 0
        for length in period_lengths
    ):
        raise ValueError("All period lengths must be positive integers.")
    if not directions:
        raise ValueError("directions must contain at least one brick orientation.")
    if any(
        len(direction) != dimension
        or any(
            not isinstance(side, int) or isinstance(side, bool) or side <= 0
            for side in direction
        )
        for direction in directions
    ):
        raise ValueError(
            "Every brick direction must contain n positive integer side lengths."
        )

    graph = nx.Graph()

    # Create all L_1 * ... * L_n * |D| representatives.
    representatives = [
        tuple(position) + tuple(direction)
        for position in itertools.product(
            *(range(length) for length in period_lengths)
        )
        for direction in sorted(directions)
    ]
    graph.add_nodes_from(representatives)

    # Generate contacts in the infinite grid, then project both endpoints.
    for brick in representatives:
        touching_bricks_in_infinite_grid = touching_bricks(
            brick=brick,
            dimension=dimension,
            directions=directions,
        )

        for touching_brick in touching_bricks_in_infinite_grid:
            graph.add_edge(
                periodic_representative(brick, period_lengths),
                periodic_representative(touching_brick, period_lengths),
            )

    return graph


def _generate_additional_colours(number_of_colours: int) -> list[str]:
    """Generate extra visually distinct colours as hexadecimal strings.

    The project's configured palette is intentionally kept unchanged outside
    the colouring call. Additional hues are generated only when a graph needs
    more colours than ``config.COLORS`` currently provides.
    """

    generated_colours = []
    golden_ratio_conjugate = 0.618033988749895
    saturation_levels = (0.62, 0.76, 0.88)
    value_levels = (0.78, 0.90, 0.98)

    for index in range(number_of_colours):
        hue = (0.11 + index * golden_ratio_conjugate) % 1.0
        saturation = saturation_levels[index % len(saturation_levels)]
        value = value_levels[(index // len(saturation_levels)) % len(value_levels)]
        red, green, blue = colorsys.hsv_to_rgb(hue, saturation, value)
        generated_colours.append(
            f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"
        )

    return generated_colours


def colour_periodic_graph(
    graph: nx.Graph,
) -> tuple[int, ColourMap, set[tuple[int, ...]]]:
    """Colour the loop-free part of the graph using the project's SAT solver.

    A self-loop makes a proper colouring of the original graph impossible.
    We therefore keep the original graph unchanged, record its looped
    vertices, and call the project's exact ``colour_graph`` function on a
    copy with self-loops removed. The returned colouring applies to the
    original vertices, but does not claim to satisfy the self-loop edges.

    If the SAT solver needs more colours than the configured palette offers,
    temporary colours are appended to ``config.COLORS``. The original palette
    is restored immediately afterwards; the returned colour map retains the
    generated hex colour values.
    """

    looped_vertices = set(nx.nodes_with_selfloops(graph))

    graph_without_loops = graph.copy()
    graph_without_loops.remove_edges_from(list(nx.selfloop_edges(graph)))

    if graph_without_loops.number_of_nodes() == 0:
        return 0, {}, looped_vertices

    original_palette_size = len(config.COLORS)
    maximum_needed_colours = graph_without_loops.number_of_nodes()
    additional_colours_needed = max(
        0,
        maximum_needed_colours - original_palette_size,
    )

    config.COLORS.extend(
        _generate_additional_colours(additional_colours_needed)
    )

    try:
        number_of_colours, colour_map = colour_graph(graph_without_loops)
    finally:
        # Do not leave changes behind in the project's shared configuration.
        del config.COLORS[original_palette_size:]

    return number_of_colours, colour_map, looped_vertices


def visualize_periodic_graph(
    period_lengths: tuple[int, ...],
    directions: set[BrickDirection],
    seed: int | None = 0,
    with_labels: bool = False,
    save_path: str | None = None,
) -> tuple[nx.Graph, ColourMap]:
    """Create, colour and draw a periodic graph.

    Vertices are coloured with the project's SAT-based ``colour_graph``
    function. Self-loop edges and their vertices are highlighted in red.
    Since a self-loop makes proper colouring impossible, the reported colour
    count applies to the graph with self-loops removed.

    The ``seed`` controls the graph layout only; colouring is determined by
    the project's SAT solver. Returns the graph and its vertex-to-colour map.
    """

    graph = create_periodic_graph(
        period_lengths=period_lengths,
        directions=directions,
    )
    dimension = len(period_lengths)

    number_of_colours, colour_map, looped_vertices = colour_periodic_graph(
        graph,
    )

    # Use a reproducible force-directed layout.
    positions = nx.spring_layout(graph, seed=seed)

    normal_edges = [
        (u, v)
        for u, v in graph.edges()
        if u != v
    ]
    self_loop_edges = list(nx.selfloop_edges(graph))

    figure, axis = plt.subplots(figsize=(12, 9))

    nx.draw_networkx_edges(
        graph,
        positions,
        edgelist=normal_edges,
        alpha=0.18,
        width=0.5,
        ax=axis,
    )

    if self_loop_edges:
        nx.draw_networkx_edges(
            graph,
            positions,
            edgelist=self_loop_edges,
            edge_color="red",
            width=2.0,
            arrows=True,
            arrowstyle="-",
            connectionstyle="arc3,rad=0.35",
            ax=axis,
        )

    vertices = list(graph.nodes())
    nx.draw_networkx_nodes(
        graph,
        positions,
        nodelist=vertices,
        node_color=[colour_map[vertex] for vertex in vertices],
        edgecolors=[
            "red" if vertex in looped_vertices else "black"
            for vertex in vertices
        ],
        linewidths=[
            2.5 if vertex in looped_vertices else 0.7
            for vertex in vertices
        ],
        node_size=420,
        ax=axis,
    )

    if with_labels:
        labels = {
            vertex: f"{vertex[:dimension]}\n{vertex[dimension:]}"
            for vertex in vertices
        }
        nx.draw_networkx_labels(
            graph,
            positions,
            labels=labels,
            font_size=7,
            ax=axis,
        )

    loop_note = (
        f"{len(looped_vertices)} vertices have self-loops; "
        "red outlines/edges mark them"
        if looped_vertices
        else "No self-loops"
    )
    period_description = " x ".join(map(str, period_lengths))
    axis.set_title(
        f"Periodic graph: {period_description}\n"
        f"{graph.number_of_nodes()} vertices, {graph.number_of_edges()} edges; "
        f"{number_of_colours} SAT colours (ignoring self-loops)\n"
        f"{loop_note}"
    )
    axis.axis("off")
    figure.tight_layout()

    if save_path is not None:
        figure.savefig(save_path, dpi=180, bbox_inches="tight")

    plt.show()

    return graph, colour_map


if __name__ == "__main__":
    from config import MY_DIRECTIONS

    visualize_periodic_graph(
        period_lengths=(4, 4, 2),
        directions=MY_DIRECTIONS,
        with_labels=False,
    )
