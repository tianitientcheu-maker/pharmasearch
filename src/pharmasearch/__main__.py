"""Read one UTF-8 search per line. Never echo input text or exception details."""

import argparse
import json
import sys
from dataclasses import asdict

from .corpus import CorpusError
from .search import Catalog


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", help="Path to a trusted local JSON catalogue")
    parser.add_argument("--exact", action="store_true", help="Disable spelling suggestions")
    parser.add_argument(
        "--limit", type=int, default=10, choices=range(1, 101), metavar="1..100"
    )
    parser.add_argument(
        "--check", action="store_true", help="Validate and print only the row count"
    )
    args = parser.parse_args()
    try:
        catalog = Catalog.load(args.catalog)
    except (CorpusError, OSError, ValueError):
        print("Cannot read or validate catalogue", file=sys.stderr)
        return 2
    if args.check:
        print(json.dumps({"products": len(catalog.corpus.products)}))
        return 0
    stream = sys.stdin.buffer
    while line := stream.readline(1027):
        if len(line) > 1026:
            print("Input line too long", file=sys.stderr)
            return 2
        try:
            text = line.removesuffix(b"\n").removesuffix(b"\r").decode("utf-8")
        except UnicodeDecodeError:
            print("Expected UTF-8", file=sys.stderr)
            return 2
        print(
            json.dumps(asdict(catalog.search(text, fuzzy=not args.exact, limit=args.limit))),
            flush=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
