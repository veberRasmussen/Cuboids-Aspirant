import networkx as nx

Vector = tuple[int, ...]


def separation_count(v: Vector, w: Vector) -> int:
    """Antal koordinater med modsatte, ikke-nul fortegn."""
    raise NotImplementedError("Implementér separation_count.")


def valid_five_tuple(vectors: list[Vector]) -> bool:
    """Fem lige lange vektorer, højst ét nul i hver og præcis én separation pr. par."""
    raise NotImplementedError("Implementér valid_five_tuple.")


def generate_vectors(dimension: int) -> list[Vector]:
    """Alle vektorer over -1,0,+1 med højst ét nul."""
    raise NotImplementedError("Generér kandidatvektorerne.")


def compatibility_graph(vectors: list[Vector]) -> nx.Graph:
    """Knuder: vektorer. Kant: præcis én separation."""
    raise NotImplementedError("Test alle par og konstruér kompatibilitetsgrafen.")


def find_five_clique(graph: nx.Graph) -> list[Vector] | None:
    """Returnér fem vektorer, eller None efter en afsluttet udtømmende søgning."""
    raise NotImplementedError("Implementér den udtømmende klikesøgning.")
