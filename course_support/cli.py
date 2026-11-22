"""Fælles input, output og beskeder til elevernes kørsler."""
import argparse
import json
from pathlib import Path
from time import perf_counter


def run(task, default_input):
    parser = argparse.ArgumentParser(description=task.__doc__)
    parser.add_argument("--input", type=Path, default=Path(default_input))
    parser.add_argument("--output", type=Path, help="Gem resultat som JSON.")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        started = perf_counter()
        result = task(data)
        output = {"result": result, "elapsed_seconds": perf_counter() - started}
        text = json.dumps(output, ensure_ascii=False, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text + "\n", encoding="utf-8")
        print(text)
    except NotImplementedError as error:
        print(f"Elevopgave mangler: {error}")
        raise SystemExit(2) from None
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Input eller resultat kunne ikke behandles: {error}\n")
