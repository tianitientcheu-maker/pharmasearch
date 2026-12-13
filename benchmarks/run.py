"""Run with python -m benchmarks.run after installing the library."""

import argparse
import json
import platform
import statistics
import tracemalloc
from collections import Counter
from math import ceil
from pathlib import Path
from time import perf_counter_ns

from pharmasearch import Catalog

from .cases import DECISIONS, panel, scenarios, stems

ROOT = Path(__file__).resolve().parents[1]


def evaluate():
    catalogue = Catalog.load(ROOT / "examples" / "catalog.json")
    failures, counts = [], Counter()
    for case, text, status, unique in DECISIONS:
        result = catalogue.search(text)
        selected = unique if status == "match" else None
        if (
            result.status != status
            or result.selected_id != selected
            or (unique and [c.id for c in result.candidates] != [unique])
            or (status == "ambiguous" and result.total < 2)
            or (status in {"incompatible", "invalid", "unknown"} and result.candidates)
        ):
            failures.append(case)
    for number, stem in enumerate(stems()):
        catalog = panel(stem)
        for kind, text, status, ids in scenarios(stem):
            counts[kind] += 1
            result = catalog.search(text)
            expected = ids if status == "match" else None
            if (
                result.status != status
                or result.selected_id != expected
                or sorted(c.id for c in result.candidates) != sorted(ids)
            ):
                failures.append(f"{kind}-{number}")
    return {
        "decisions": len(DECISIONS),
        "matrix": sum(counts.values()),
        "groups": dict(counts),
        "failed": failures,
    }


def label(n):
    return "zex" + "".join(chr(97 + (n // (26**i)) % 26) for i in range(5))


def performance(size, runs):
    data = {
        "schema": 1,
        "version": "1",
        "source": "Invented names",
        "products": [
            {
                "id": f"p{i}",
                "name": label(i),
                "form": "tablet",
                "ingredients": [{"name": "alofaren", "strength": "25 mg"}],
            }
            for i in range(size)
        ],
    }
    start = perf_counter_ns()
    catalogue = Catalog(data)
    build = (perf_counter_ns() - start) / 1e6
    timings = {}
    for kind, text in (
        ("exact", label(size - 1) + " 25 mg cp"),
        ("near", "x" + label(0)[1:] + " 25 mg cp"),
        ("unknown", "qqqqqqqq 25 mg cp"),
    ):
        catalogue.search(text)
        durations = []
        for _ in range(runs):
            start = perf_counter_ns()
            catalogue.search(text)
            durations.append((perf_counter_ns() - start) / 1e6)
        timings[kind] = {
            "median_ms": round(statistics.median(durations), 4),
            "p95_ms": round(sorted(durations)[ceil(0.95 * runs) - 1], 4),
        }
    tracemalloc.start()
    Catalog(data)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "products": size,
        "iterations_per_path": runs,
        "build_ms": round(build, 3),
        "peak_build_python_bytes": peak,
        "search": timings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=1000)
    parser.add_argument("--runs", type=int, default=30)
    options = parser.parse_args()
    if not (1 <= options.size <= 50000 and 1 <= options.runs <= 1000):
        parser.error("size must be 1..50000 and runs 1..1000")
    report = evaluate()
    report["platform"] = [platform.system(), platform.machine(), platform.python_version()]
    report["performance"] = performance(options.size, options.runs)
    print(json.dumps(report, indent=2))
    return int(bool(report["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())
