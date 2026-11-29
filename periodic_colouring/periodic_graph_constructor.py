
import networkx as nx
import matplotlib.pyplot as plt

from config import (
    DIMENSION,
    MY_DIRECTIONS,
    Brick,
    BrickDirection,
    TOUCHING,
)

from common.bricks.touching_bricks import touching_bricks
from common.bricks.touch_type import touch_type

# Ret til den faktiske placering af din colour_graph.py
from common.coloring_engine.satisfiability.colour_graph import colour_graph


# ==================================================
# 1. CREATE PERIODIC GRAPH
# ==================================================

def create_periodic_graph(
    x_length: int,
    y_length: int,
    z_length: int,
    directions: set[BrickDirection],
) -> nx.Graph:

    """
    Create a periodic graph of bricks.

    Nodes:
        (x, y, z, dx, dy, dz)

    Edges:
        Two nodes are connected if their corresponding bricks
        are touching, including across periodic boundaries.

    Self-loops are preserved.
    """

    lengths = (x_length, y_length, z_length)

    if any(
        not isinstance(length, int) or isinstance(length, bool)
        or length <= 0
        for length in lengths
    ):
        raise ValueError("All periodic lengths must be positive integers.")

    if DIMENSION != 3:
        raise ValueError("This implementation requires DIMENSION = 3.")

    if not directions:
        raise ValueError("Directions cannot be empty.")

    for direction in directions:
        if len(direction) != DIMENSION:
            raise ValueError(f"Every direction must have {DIMENSION} coordinates.")

        if any(value <= 0 for value in direction):
            raise ValueError("Brick dimensions must be positive.")

    G = nx.Graph()

    # --------------------------------------------------
    # Generate all nodes
    # --------------------------------------------------

    nodes: set[Brick] = set()

    for x in range(x_length):
        for y in range(y_length):
            for z in range(z_length):
                for dx, dy, dz in directions:
                    nodes.add((x, y, z, dx, dy, dz))

    G.add_nodes_from(nodes)

    # --------------------------------------------------
    # Generate edges between touching bricks
    # --------------------------------------------------

    for brick in nodes:

        adjacent_bricks = touching_bricks(
            brick,
            dimension=DIMENSION,
            directions=directions
        )

        for adjacent in adjacent_bricks:

            # Apply periodic boundaries
            periodic_adjacent = (
                adjacent[0] % x_length,
                adjacent[1] % y_length,
                adjacent[2] % z_length,
                *adjacent[3:]
            )

            if periodic_adjacent not in nodes:
                continue

            if touch_type(brick, adjacent) == TOUCHING:
                G.add_edge(brick, periodic_adjacent)

    return G


# ==================================================
# 2. CREATE AND COLOUR PERIODIC GRAPH
# ==================================================

def build_and_colour_periodic_graph(
    x_length: int,
    y_length: int,
    z_length: int,
    directions: set[BrickDirection],
    minimal_attempt: int = 1,
):
    """
    Construct the graph and colour it if possible.

    Returns:
        graph, colouring

    If self-loops exist, colouring is None.
    """

    # Validate colouring input
    if minimal_attempt < 1:
        raise ValueError("minimal_attempt must be at least 1.")

    # Construct graph
    G = create_periodic_graph(
        x_length,
        y_length,
        z_length,
        directions
    )

    print("\n--- Graph construction ---")
    print("Nodes:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())
    print("Self-loops:", nx.number_of_selfloops(G))
    print("Connected components:", nx.number_connected_components(G))

    # Check for self-loops before SAT colouring
    self_loops = list(nx.selfloop_edges(G))

    if self_loops:

        print("\n--- Colouring failed ---")
        print("The graph contains self-loops.")
        print("Uncolourable nodes:", [node for node, _ in self_loops])

        return G, None

    # Perform SAT colouring
    print("\n--- SAT colouring ---")

    colouring = colour_graph(
        G,
        minimal_attempt=minimal_attempt
    )

    chromatic_number, colour_map = colouring

    print("Chromatic number:", chromatic_number)
    print("Coloured nodes:", len(colour_map))

    return G, colouring


# ==================================================
# 3. NETWORKX GRAPH VISUALIZATION
# ==================================================

def visualize_graph(
    G: nx.Graph,
    colouring=None,
):
    """
    Visualize the graph using a 2D spring layout.

    Nodes are coloured according to the SAT colouring.
    Edges represent touching bricks.
    Self-loops are highlighted separately.
    """

    plt.figure(figsize=(12, 9))

    # Generate node positions
    positions = nx.spring_layout(
        G,
        seed=42,
        iterations=100
    )

    # Get node colours
    if colouring is not None:
        chromatic_number, colour_map = colouring
        node_colours = [
            colour_map.get(node, "grey")
            for node in G.nodes()
        ]
    else:
        chromatic_number = None
        node_colours = ["lightgrey"] * G.number_of_nodes()

    # Draw graph
    nx.draw_networkx_edges(
        G,
        positions,
        alpha=0.35,
        width=0.8
    )

    nx.draw_networkx_nodes(
        G,
        positions,
        node_color=node_colours,
        node_size=100,
        edgecolors="black",
        linewidths=0.4
    )

    # Highlight self-loops
    self_loops = list(nx.selfloop_edges(G))

    if self_loops:
        loop_nodes = [node for node, _ in self_loops]

        nx.draw_networkx_nodes(
            G,
            positions,
            nodelist=loop_nodes,
            node_color="none",
            edgecolors="red",
            node_size=220,
            linewidths=2
        )

    title = "Periodic Graph"

    if chromatic_number is not None:
        title += f" | Chromatic number: {chromatic_number}"

    if self_loops:
        title += f" | Self-loops: {len(self_loops)}"

    plt.title(title)
    plt.axis("off")
    plt.tight_layout()
    plt.show()


# ==================================================
# 4. 3D LATTICE VISUALIZATION
# ==================================================

def visualize_lattice(
    G: nx.Graph,
    x_length: int,
    y_length: int,
    z_length: int,
    colouring=None,
):
    """
    Visualize nodes in their actual 3D lattice positions.

    Each node is represented by its (x,y,z) position.
    Different directions at the same position receive
    a small visual offset to prevent overlap.

    Colours represent the SAT colouring.
    """

    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection="3d")

    if colouring is not None:
        chromatic_number, colour_map = colouring
    else:
        chromatic_number = None
        colour_map = {}

    # Small offset to separate different directions
    offset_scale = 0.12

    for node in G.nodes():

        x, y, z, dx, dy, dz = node

        # Offset based on brick direction
        offset = (
            dx / max(dx, dy, dz),
            dy / max(dx, dy, dz),
            dz / max(dx, dy, dz)
        )

        px = x + offset_scale * offset[0]
        py = y + offset_scale * offset[1]
        pz = z + offset_scale * offset[2]

        colour = colour_map.get(node, "lightgrey")

        # Mark self-loop nodes with a black border
        is_self_loop = G.has_edge(node, node)

        ax.scatter(
            px, py, pz,
            color=colour,
            s=90,
            edgecolors="red" if is_self_loop else "black",
            linewidths=1.5 if is_self_loop else 0.5
        )

    # Set lattice boundaries
    ax.set_xlim(-0.5, x_length)
    ax.set_ylim(-0.5, y_length)
    ax.set_zlim(-0.5, z_length)

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")

    title = "3D Periodic Lattice"

    if chromatic_number is not None:
        title += f" | Chromatic number: {chromatic_number}"

    plt.title(title)
    plt.tight_layout()
    plt.show()


# ==================================================
# 5. MAIN
# ==================================================

if __name__ == "__main__":

    X_LENGTH = 10
    Y_LENGTH = 10
    Z_LENGTH = 2

    G, colouring = build_and_colour_periodic_graph(
        x_length=X_LENGTH,
        y_length=Y_LENGTH,
        z_length=Z_LENGTH,
        directions=MY_DIRECTIONS,
        minimal_attempt=1
    )

    # Visualize graph
    visualize_graph(G, colouring)

    # Visualize 3D lattice
    visualize_lattice(
        G,
        X_LENGTH,
        Y_LENGTH,
        Z_LENGTH,
        colouring
    )
