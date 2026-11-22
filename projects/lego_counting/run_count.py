from pathlib import Path
from course_support.cli import run
from projects.lego_counting.enumeration import enumerate_buildings
from projects.lego_counting.geometry import valid_building


def task(data):
    """Optæl små LEGO-bygninger; gem evt. repræsentanter til visualisering."""
    buildings = enumerate_buildings(data["number_of_bricks"])
    if not all(valid_building(b) for b in buildings):
        raise ValueError("En genereret bygning bestod ikke kontrollen.")
    result = {"number_of_bricks": data["number_of_bricks"], "count": len(buildings)}
    if data.get("include_buildings", False):
        result["buildings"] = sorted(buildings)
    return result


if __name__ == "__main__":
    run(task, Path(__file__).parent / "examples" / "small.json")
