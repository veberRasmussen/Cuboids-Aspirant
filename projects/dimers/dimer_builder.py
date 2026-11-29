
import itertools
import networkx as nx
import matplotlib.pyplot as plt


# ==================================================
# 1. GENERATE BRICKS
# ==================================================

def generate_bricks(
    dimension: int,
    grid_lengths: tuple[int, ...],
) -> set[tuple[int, ...]]:

    if dimension < 1:
        raise ValueError("Dimension must be positive.")

    if len(grid_lengths) != dimension:
        raise ValueError("grid_lengths must match dimension.")

    if any(length <= 0 for length in grid_lengths):
        raise ValueError("Grid lengths must be positive.")

    bricks = set()

    for long_axis in range(dimension):

        side_lengths = [1] * dimension
        side_lengths[long_axis] = 2

        position_ranges = [
            range(grid_lengths[i] - side_lengths[i] + 1)
            for i in range(dimension)
        ]

        for position in itertools.product(*position_ranges):
            bricks.add(tuple(position) + tuple(side_lengths))

    return bricks


# ==================================================
# 2. TOUCH TYPE
# ==================================================

def touch_type(
    brick1: tuple[int, ...],
    brick2: tuple[int, ...],
    dimension: int,
) -> str:

    overlap_count = 0
    tangent_count = 0

    for i in range(dimension):

        start1 = brick1[i]
        end1 = start1 + brick1[dimension + i]

        start2 = brick2[i]
        end2 = start2 + brick2[dimension + i]

        if end1 < start2 or end2 < start1:
            return "nottouching"

        elif end1 == start2 or end2 == start1:
            tangent_count += 1

        else:
            overlap_count += 1

    if overlap_count == dimension:
        return "overlapping"

    elif overlap_count == dimension - 1 and tangent_count == 1:
        return "touching"

    return "nottouching"


# ==================================================
# 3. CREATE CONTACT GRAPH
# ==================================================

def create_contact_graph(
    bricks: set[tuple[int, ...]],
    dimension: int,
) -> nx.Graph:

    G = nx.Graph()
    G.add_nodes_from(bricks)

    for brick1, brick2 in itertools.combinations(bricks, 2):

        if touch_type(brick1, brick2, dimension) == "touching":
            G.add_edge(brick1, brick2)

    return G


# ==================================================
# 4. CLIQUE ANALYSIS
# ==================================================

def analyze_cliques(G: nx.Graph):

    maximal_cliques = list(nx.find_cliques(G))

    number_of_cliques = len(maximal_cliques)

    maximum_clique_size = max(
        (len(clique) for clique in maximal_cliques),
        default=0
    )

    largest_cliques = [
        clique for clique in maximal_cliques
        if len(clique) == maximum_clique_size
    ]

    return {
        "number_of_cliques": number_of_cliques,
        "maximum_clique_size": maximum_clique_size,
        "number_of_largest_cliques": len(largest_cliques),
        "largest_cliques": largest_cliques,
        "maximal_clique_sizes": [
            len(clique) for clique in maximal_cliques
        ],
    }


# ==================================================
# 5. CONTACT ANALYSIS
# ==================================================

def analyze_contacts(G: nx.Graph):

    degrees = dict(G.degree())

    number_of_nodes = G.number_of_nodes()
    number_of_edges = G.number_of_edges()

    average_contacts = (
        sum(degrees.values()) / number_of_nodes
        if number_of_nodes > 0 else 0
    )

    return {
        "number_of_contacts": number_of_edges,
        "average_contacts": average_contacts,
        "maximum_contacts": max(degrees.values(), default=0),
        "minimum_contacts": min(degrees.values(), default=0),
    }


# ==================================================
# 6. VISUALIZE CONTACT GRAPH
# ==================================================

def visualize_contact_graph(
    G: nx.Graph,
    clique_analysis: dict,
):

    plt.figure(figsize=(13, 10))

    # Position nodes using spring layout
    positions = nx.spring_layout(
        G,
        seed=42,
        iterations=100
    )

    # Identify nodes belonging to at least one largest clique
    largest_clique_nodes = set()

    for clique in clique_analysis["largest_cliques"]:
        largest_clique_nodes.update(clique)

    # Colour nodes according to clique membership
    node_colours = [
        "tomato" if node in largest_clique_nodes else "skyblue"
        for node in G.nodes()
    ]

    # Draw edges
    nx.draw_networkx_edges(
        G,
        positions,
        alpha=0.3,
        width=0.8
    )

    # Draw nodes
    nx.draw_networkx_nodes(
        G,
        positions,
        node_color=node_colours,
        node_size=100,
        edgecolors="black",
        linewidths=0.4
    )

    plt.title(
        f"Contact Graph | "
        f"Nodes: {G.number_of_nodes()} | "
        f"Edges: {G.number_of_edges()} | "
        f"Maximum clique: {clique_analysis['maximum_clique_size']}"
    )

    plt.axis("off")
    plt.tight_layout()
    plt.show()


# ==================================================
# 7. PRINT RESULTS
# ==================================================

def print_results(
    dimension: int,
    grid_lengths: tuple[int, ...],
    G: nx.Graph,
    clique_results: dict,
    contact_results: dict,
):

    print("\n" + "=" * 50)
    print("HYPERCUBE CONTACT GRAPH ANALYSIS")
    print("=" * 50)

    print("\n--- INPUT ---")
    print("Dimension:", dimension)
    print("Grid lengths:", grid_lengths)

    print("\n--- GRAPH STRUCTURE ---")
    print("Number of bricks:", G.number_of_nodes())
    print("Number of contact surfaces:", contact_results["number_of_contacts"])
    print("Connected components:", nx.number_connected_components(G))
    print("Average contacts per brick:", round(contact_results["average_contacts"], 3))
    print("Maximum contacts per brick:", contact_results["maximum_contacts"])
    print("Minimum contacts per brick:", contact_results["minimum_contacts"])

    print("\n--- CLIQUE ANALYSIS ---")
    print("Number of maximal cliques:", clique_results["number_of_cliques"])
    print("Maximum clique size:", clique_results["maximum_clique_size"])
    print("Number of largest cliques:", clique_results["number_of_largest_cliques"])

    if clique_results["maximal_clique_sizes"]:
        sizes = clique_results["maximal_clique_sizes"]

        print("Smallest maximal clique:", min(sizes))
        print("Largest maximal clique:", max(sizes))
        print("Average maximal clique size:", round(sum(sizes) / len(sizes), 3))

    print("\n--- END ---")
    print("=" * 50)


# ==================================================
# 8. MAIN
# ==================================================

if __name__ == "__main__":

    DIMENSION = 5
    GRID_LENGTHS = (4,) * DIMENSION

    bricks = generate_bricks(
        dimension=DIMENSION,
        grid_lengths=GRID_LENGTHS
    )

    G = create_contact_graph(
        bricks=bricks,
        dimension=DIMENSION
    )

    clique_results = analyze_cliques(G)
    contact_results = analyze_contacts(G)

    print_results(
        DIMENSION,
        GRID_LENGTHS,
        G,
        clique_results,
        contact_results
    )

    visualize_contact_graph(
        G,
        clique_results
    )
