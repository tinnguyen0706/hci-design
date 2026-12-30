from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict

from corpus import load_principles, load_sources
from validate import validate


def report() -> dict:
    errors = validate()
    if errors:
        raise ValueError("corpus validation failed: " + "; ".join(errors))
    principles = load_principles()
    sources = load_sources()
    cited = {citation["source_id"] for principle in principles for citation in principle["sources"]}
    source_by_id = {source["id"]: source for source in sources}
    unused = sorted(source_by_id.keys() - cited)

    evidence = defaultdict(Counter)
    for source in sources:
        bucket = "cited" if source["id"] in cited else "unused"
        evidence[source["evidence_type"]][bucket] += 1
    categories = defaultdict(set)
    for principle in principles:
        categories[principle["category"]].update(citation["source_id"] for citation in principle["sources"])

    return {
        "note": "Counts describe registry metadata and citations; they do not measure compliance or source quality.",
        "sources": {"registry": len(sources), "cited": len(cited), "unused": len(unused)},
        "by_evidence_type": {
            name: {"registry": counts["cited"] + counts["unused"], "cited": counts["cited"], "unused": counts["unused"]}
            for name, counts in sorted(evidence.items())
        },
        "by_principle_category": {
            name: {"principles": sum(p["category"] == name for p in principles), "distinct_sources_cited": len(ids)}
            for name, ids in sorted(categories.items())
        },
        "unused_ids": unused,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarize source citations in the validated HCI corpus.")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--unused", action="store_true", help="list unused source IDs")
    args = parser.parse_args()
    try:
        data = report()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"coverage: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        sources = data["sources"]
        print(f"Sources cited: {sources['cited']} / {sources['registry']} ({sources['unused']} unused)")
        print("By evidence type:")
        for name, counts in data["by_evidence_type"].items():
            print(f"  {name}: {counts['cited']} cited, {counts['unused']} unused / {counts['registry']}")
        print("By principle category (principles; distinct cited sources):")
        for name, counts in data["by_principle_category"].items():
            print(f"  {name}: {counts['principles']}; {counts['distinct_sources_cited']}")
        if args.unused:
            print("Unused source IDs:")
            for source_id in data["unused_ids"]:
                print(f"  {source_id}")
        print(data["note"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
