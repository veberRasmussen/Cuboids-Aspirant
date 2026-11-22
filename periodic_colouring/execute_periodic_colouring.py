from pathlib import Path
import networkx as nx
from course_support.cli import run
from common.coloring_engine.satisfiability.colour_graph import colour_graph
from periodic_colouring.periodic_graph_constructor import create_periodic_graph
from periodic_colouring.inherited_colouring import verify_colouring, inherit_colouring


def task(data):
    """Konstruér en periodisk graf, farv den, og gem en kontrolleret farvetabel."""
    period = tuple(data["period"])
    directions = {tuple(d) for d in data["directions"]}
    graph = create_periodic_graph(*period, directions=directions)
    # Den udleverede colour_graph stopper ikke på en graf med løkker.
    if nx.number_of_selfloops(graph):
        raise ValueError("Perioden giver løkker og kan ikke farves. Vælg en anden periode.")
    count, colours = colour_graph(graph)
    if not verify_colouring(graph, colours):
        raise ValueError("Farvetabellen bestod ikke jeres kontrollør.")
    table = [{"root": list(b[:3]), "direction": list(b[3:]), "colour": colours[b]}
             for b in sorted(graph.nodes)]
    result = {"number_of_colours": count, "table": table}
    if data.get("building"):
        building = {tuple(b) for b in data["building"]}
        inherited = inherit_colouring(building, period, colours)
        result["building_colours"] = [
            {"brick": list(b), "colour": inherited[b]} for b in sorted(building)]
    return result


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "unit_cubes.json")
