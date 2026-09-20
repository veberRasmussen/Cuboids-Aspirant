from common.buildings.visualisation.draw_building import draw_building
from common.coloring_engine.satisfiability.colour_building import colour_building
from config import MY_DIRECTIONS
from common.graphs.draw_graph import draw_graph
from common.graphs.graph_from_building import graph_from_building
from common.buildings.extract_critical import extract_critical, extract_critical_combined
import random
from config import RANDOM_SEED
from active_builder_config import create_building


def main():

    if RANDOM_SEED is not None:
        random.seed(RANDOM_SEED)
"""Create a building, optionally extract critical, and analyze it."""
# NOTES: SEED Doesn't work
# IDEAS til højt kromatisk tal: Implementer random støj, Fyld efter form fx pritor enkel punkt og skab cirkel
# (Fortsat): Omfarvning eller bryd med farvning imens den genereres og måske symmetri eller lign.
# ============================================================================
# CONFIGURATION
# ============================================================================
MAKE_CRITICAL = False
DRAW_GRAPH = False
NUMBER_OF_BRICKS = 80
NUMBER_OF_RANDOM_BRICKS = 0
INITIAL_GRID = 10
RANDOM_SEED = 2
# ============================================================================


def main():
    """Create, analyze, and visualize a building."""

    print("\n" + "=" * 70)
    print("BUILDING and COLOURING")
    print("=" * 70)

    # Create building
    print("\nCreating building...")
    building = create_building(
        NUMBER_OF_BRICKS,
        NUMBER_OF_RANDOM_BRICKS,
        INITIAL_GRID,
        MY_DIRECTIONS
    )
    print(f"Building created with {len(building)} bricks")

    # Extract critical if requested
    if MAKE_CRITICAL:
        print("\nExtracting critical building...")
        building = extract_critical_combined(building)
        print(f"Critical building has {len(building)} bricks")

    # Compute coloring
    print("\nComputing coloring...")
    colouring = colour_building(building)
    chromatic_number, color_map = colouring
    print(f"Chromatic number: {chromatic_number}")
    print(f"Colour map: {color_map}")

    print("\n" + "=" * 70)
    print("VISUALIZATION")
    print("=" * 70)

    # Draw building
    print("\nDrawing 3D building...")
    draw_building(color_map)

    if DRAW_GRAPH:
        # Draw graph
        print("Drawing contact graph...")
        graph = graph_from_building(building)
        draw_graph(graph, color_map)

    print("\n" + "=" * 70)
    print("finished")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
