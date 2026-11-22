from pathlib import Path
from course_support.cli import run
from projects.dimers.builder import create_building
from projects.dimers.contact import contact_graph


def task(data):
    """Byg dimere og konstruér kontaktgrafen i den angivne dimension."""
    dimension = data["dimension"]
    building = create_building(data["number_of_bricks"], dimension,
                              {tuple(d) for d in data["directions"]})
    graph = contact_graph(building, dimension)
    return {"building": sorted(building), "nodes": graph.number_of_nodes(),
            "edges": graph.number_of_edges()}


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "builder.json")
