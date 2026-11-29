import networkx as nx
from config import BrickDirection, DIMENSION, MY_DIRECTIONS
from common.bricks.touching_bricks import touching_bricks
from common.bricks.touch_type import touch_type, TOUCHING
from common.coloring_engine.satisfiability.colour_graph import colour_graph

def create_periodic_graph(
    x_length: int, y_length: int, z_length: int,
    directions: set[BrickDirection],
) -> nx.Graph:
    """Create a periodic graph and preserve loops."""

    G = nx.Graph()

    # Project a brick into the periodic cell
    def project_to_periodic_cell(b):
        x, y, z, dx, dy, dz = b

        return (
            x % x_length,
            y % y_length,
            z % z_length,
            dx, dy, dz
        )

    # Create all vertices
    for x in range(x_length):
        for y in range(y_length):
            for z in range(z_length):
                for direction in directions:
                    dx, dy, dz = direction
                    G.add_node((x, y, z, dx, dy, dz))

        # Create edges
    for b in list(G.nodes):

        adjacent_bricks = touching_bricks(
            b,
            dimension=DIMENSION,
            directions=directions,
        )

        for b_prime in adjacent_bricks:
            if touch_type(b, b_prime) == TOUCHING:
                G.add_edge(
                    project_to_periodic_cell(b),
                    project_to_periodic_cell(b_prime)
            )
    return G
# Test the graph constructor
if __name__ == "__main__":

    G = create_periodic_graph(
        x_length=2,
        y_length=2,
        z_length=2,
        directions=MY_DIRECTIONS
    )

    print("\n--- Periodic Graph Results ---")
    print("Number of vertices:", G.number_of_nodes())
    print("Number of edges:", G.number_of_edges())
    print("Number of self-loops:", nx.number_of_selfloops(G))

    #print("\nVertices:")
    #for node in G.nodes:
     #   print(node)

    #print("\nEdges:")
    #for edge in G.edges:
    #   print(edge)

 #Colour the graph
    chromatic_number, colour_map = colour_graph(G)

    print("\n--- Graph Colouring Results ---")
    print("Chromatic number:", chromatic_number)
    print("Colour map:")

    for node, colour in colour_map.items():
        print(node, ":", colour)

