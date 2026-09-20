from config import Building

from common.coloring_engine.satisfiability.satisfiability import (
    satisfiability_from_graph
)

from common.graphs.graph_from_building import (
    graph_from_building
)


def exact_chromatic_number(graph) -> int:
    """
    Calculate the exact chromatic number of a graph using SAT.

    This does NOT depend on COLORS, so the graph may require
    more colours than are available for visualization.
    """

    number_of_nodes = graph.number_of_nodes()

    if number_of_nodes == 0:
        return 0

    nodes = list(graph.nodes())

    node_index = {
        node: index
        for index, node in enumerate(nodes)
    }

    chromatic_number = 1

    while True:

        satisfiable, _ = satisfiability_from_graph(
            graph,
            node_index,
            chromatic_number
        )

        if satisfiable:
            return chromatic_number

        chromatic_number += 1


def extract_critical(
        building: Building
) -> Building:
    """
    Extract a vertex-chromatic-critical subgraph.

    The returned building has the same exact chromatic number
    as the input building.

    Additionally, every remaining brick is essential:

        χ(G - v) < χ(G)

    for every brick v in the returned building.

    In other words, removing ANY single brick lowers the
    chromatic number.
    """

    graph = graph_from_building(building)

    # ========================================================
    # Find the exact chromatic number of the original graph.
    # ========================================================

    target_chromatic_number = exact_chromatic_number(graph)

    # ========================================================
    # Repeatedly try to remove bricks.
    #
    # We must keep repeating because removing one brick can
    # make another brick removable.
    # ========================================================

    changed = True

    while changed:

        changed = False

        # ----------------------------------------------------
        # Work on a snapshot because the graph can change
        # during the loop.
        # ----------------------------------------------------

        bricks = list(graph.nodes())

        for brick in bricks:

            if brick not in graph:
                continue

            # =================================================
            # Theorem-based cheap check.
            #
            # In a k-chromatic critical graph:
            #
            #     degree(v) >= k - 1
            #
            # Therefore a brick with degree < k-1 cannot be
            # essential and can safely be removed.
            # =================================================

            if graph.degree[brick] < target_chromatic_number - 1:

                graph.remove_node(brick)

                changed = True

                # ------------------------------------------------
                # Restart from the beginning.
                #
                # Removing this brick may have made another
                # brick low-degree.
                # ------------------------------------------------

                break

            # =================================================
            # Exact test.
            #
            # Temporarily remove the brick and calculate χ.
            # =================================================

            neighbours = list(
                graph.neighbors(brick)
            )

            graph.remove_node(brick)

            chromatic_number_after_removal = (
                exact_chromatic_number(graph)
            )

            # -------------------------------------------------
            # If χ stays the same, the brick was NOT essential.
            # Permanently remove it.
            # -------------------------------------------------

            if (
                chromatic_number_after_removal
                == target_chromatic_number
            ):

                changed = True

                # ------------------------------------------------
                # Restart because the graph has changed.
                # ------------------------------------------------

                break

            # =================================================
            # Otherwise the brick IS essential.
            #
            # Restore it and continue checking the next brick.
            # =================================================

            graph.add_node(brick)

            graph.add_edges_from(
                (brick, neighbour)
                for neighbour in neighbours
            )

        # ----------------------------------------------------
        # If we removed something, start another full pass.
        # ----------------------------------------------------

    # ========================================================
    # Final verification
    # ========================================================

    final_chromatic_number = exact_chromatic_number(graph)

    if final_chromatic_number != target_chromatic_number:
        raise RuntimeError(
            "Critical extraction changed the chromatic number: "
            f"expected {target_chromatic_number}, "
            f"got {final_chromatic_number}."
        )

    # ========================================================
    # Verify EVERY remaining brick is essential.
    #
    # This is deliberately an explicit final check so that
    # the function guarantees the property you asked for.
    # ========================================================

    for brick in list(graph.nodes()):

        neighbours = list(
            graph.neighbors(brick)
        )

        graph.remove_node(brick)

        chromatic_number_after_removal = (
            exact_chromatic_number(graph)
        )

        # Restore the brick immediately.
        graph.add_node(brick)

        graph.add_edges_from(
            (brick, neighbour)
            for neighbour in neighbours
        )

        if (
            chromatic_number_after_removal
            >= target_chromatic_number
        ):

            raise RuntimeError(
                "Critical extraction failed: "
                "a remaining brick can be removed without "
                "lowering the chromatic number."
            )

    # ========================================================
    # Final information
    # ========================================================

    return set(graph.nodes())


def extract_critical_combined(
        building: Building
) -> Building:
    """
    Compatibility wrapper.
    """

    return extract_critical(building)
