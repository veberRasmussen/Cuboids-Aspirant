import random

from config import Building, Colouring, COLORS
from common.graphs.graph_from_building import graph_from_building


# ------------------------------------------------------------
# Greedy colouring settings
# ------------------------------------------------------------

# Number of greedy attempts performed on the SAME graph.
NUMBER_OF_ATTEMPTS = 10


def greedy_colour_graph(
        graph,
        rng: random.Random
) -> tuple[int, dict]:
    """
    Colour a graph using randomized greedy DSATUR.

    At every step:

        1. Find the uncoloured vertices with the highest
           saturation.

        2. Among those, find the ones with the highest degree.

        3. Randomly choose one of the tied vertices.

        4. Give it the lowest-numbered colour that is not
           used by one of its already-coloured neighbours.

    The graph itself never changes.
    Only the greedy ordering changes between attempts.
    """

    # --------------------------------------------------------
    # brick -> colour number
    #
    # 0 -> COLORS[0]
    # 1 -> COLORS[1]
    # 2 -> COLORS[2]
    # ...
    # --------------------------------------------------------

    colour_numbers: dict = {}

    # --------------------------------------------------------
    # All bricks start uncoloured.
    # --------------------------------------------------------

    uncoloured = set(graph.nodes())

    # --------------------------------------------------------
    # Pre-calculate degree.
    # --------------------------------------------------------

    degrees = {
        brick: graph.degree(brick)
        for brick in graph.nodes()
    }

    # --------------------------------------------------------
    # Greedy DSATUR
    # --------------------------------------------------------

    while uncoloured:

        # ----------------------------------------------------
        # Calculate saturation for every uncoloured brick.
        #
        # Saturation = number of DIFFERENT colours currently
        # used by its coloured neighbours.
        # ----------------------------------------------------

        saturation = {}

        for brick in uncoloured:

            neighbour_colours = {
                colour_numbers[neighbour]
                for neighbour in graph.neighbors(brick)
                if neighbour in colour_numbers
            }

            saturation[brick] = len(neighbour_colours)

        # ----------------------------------------------------
        # Highest saturation first.
        # ----------------------------------------------------

        max_saturation = max(
            saturation[brick]
            for brick in uncoloured
        )

        candidates = [
            brick
            for brick in uncoloured
            if saturation[brick] == max_saturation
        ]

        # ----------------------------------------------------
        # Highest degree breaks the saturation tie.
        # ----------------------------------------------------

        max_degree = max(
            degrees[brick]
            for brick in candidates
        )

        candidates = [
            brick
            for brick in candidates
            if degrees[brick] == max_degree
        ]

        # ----------------------------------------------------
        # Make candidate order deterministic.
        #
        # This is important for reproducibility when using
        # the same random seed.
        # ----------------------------------------------------

        candidates = sorted(
            candidates,
            key=repr
        )

        # ----------------------------------------------------
        # Randomly choose between equally good candidates.
        # ----------------------------------------------------

        brick = rng.choice(candidates)

        # ----------------------------------------------------
        # Find colours used by already-coloured neighbours.
        # ----------------------------------------------------

        used_colours = {
            colour_numbers[neighbour]
            for neighbour in graph.neighbors(brick)
            if neighbour in colour_numbers
        }

        # ----------------------------------------------------
        # Choose the LOWEST-numbered available colour.
        # ----------------------------------------------------

        colour = 0

        while colour in used_colours:
            colour += 1

        colour_numbers[brick] = colour

        # ----------------------------------------------------
        # Brick is now coloured.
        # ----------------------------------------------------

        uncoloured.remove(brick)

    # --------------------------------------------------------
    # Count the colours used.
    # --------------------------------------------------------

    if colour_numbers:
        number_of_colours = max(
            colour_numbers.values()
        ) + 1
    else:
        number_of_colours = 0

    return number_of_colours, colour_numbers


def colour_building(
        building: Building,
        minimal_attempt: int = 1,
        number_of_attempts: int = NUMBER_OF_ATTEMPTS,
        seed: int | None = None
) -> Colouring:

    # --------------------------------------------------------
    # Build the graph ONCE.
    #
    # Every colouring attempt works on this exact same graph.
    # --------------------------------------------------------

    graph = graph_from_building(building)

    # --------------------------------------------------------
    # Create a local random generator.
    #
    # Same graph + same seed = same sequence of greedy
    # colouring attempts.
    # --------------------------------------------------------

    rng = random.Random(seed)

    # --------------------------------------------------------
    # Validate number of attempts.
    # --------------------------------------------------------

    if number_of_attempts < 1:
        raise ValueError(
            "number_of_attempts must be at least 1."
        )

    # --------------------------------------------------------
    # Best result found.
    #
    # Initialize the dictionary immediately so it can never
    # be None when we later call .items().
    # --------------------------------------------------------

    best_number_of_colours = float("inf")
    best_colour_numbers: dict = {}

    # --------------------------------------------------------
    # Run multiple greedy colourings.
    # --------------------------------------------------------

    for attempt in range(1, number_of_attempts + 1):

        number_of_colours, colour_numbers = greedy_colour_graph(
            graph,
            rng
        )

        # ----------------------------------------------------
        # Check whether this is the best result so far.
        # ----------------------------------------------------

        is_new_best = (
            number_of_colours < best_number_of_colours
        )

        if is_new_best:

            best_number_of_colours = number_of_colours
            best_colour_numbers = colour_numbers.copy()

    # --------------------------------------------------------
    # Convert colour numbers into colour names.
    # --------------------------------------------------------

    colour_map = {}

    for brick, colour_number in best_colour_numbers.items():

        if colour_number >= len(COLORS):
            raise ValueError(
                f"Greedy colouring requires at least "
                f"{colour_number + 1} colours, but only "
                f"{len(COLORS)} colours are defined."
            )

        colour_map[brick] = COLORS[colour_number]

    # --------------------------------------------------------
    # Convert infinity back to an integer.
    #
    # This should never happen because we require at least
    # one attempt, but keeping the check makes the function
    # safer.
    # --------------------------------------------------------

    if best_number_of_colours == float("inf"):
        best_number_of_colours = 0

    # --------------------------------------------------------
    # Final result.
    # --------------------------------------------------------

    return int(best_number_of_colours), colour_map