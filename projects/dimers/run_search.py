from pathlib import Path
from course_support.cli import run
from projects.dimers.sign_vectors import (
    generate_vectors, compatibility_graph, find_five_clique, valid_five_tuple,
)


def task(data):
    """Søg efter fem fortegnsvektorer. Start småt, og prøv derefter dimension syv."""
    vectors = generate_vectors(data["dimension"])
    graph = compatibility_graph(vectors)
    witness = find_five_clique(graph)
    if witness is not None and not valid_five_tuple(witness):
        raise ValueError("Det fundne vidne bestod ikke kontrollen.")
    return {"dimension": data["dimension"], "vectors": len(vectors),
            "edges": graph.number_of_edges(), "witness": witness}


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "small.json")
