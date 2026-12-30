from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from corpus import ROOT, load_principles, load_sources


def _resolve(schema: dict, pointer: str) -> dict:
    if not pointer.startswith("#/"):
        raise ValueError(f"unsupported schema reference {pointer!r}")
    node = schema
    for part in pointer[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def _validate(value, spec: dict, schema: dict, location: str, errors: list[str]) -> None:
    if "$ref" in spec:
        _validate(value, _resolve(schema, spec["$ref"]), schema, location, errors)
        return
    expected = spec.get("type")
    matches = {
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
        "string": lambda v: isinstance(v, str),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    }
    if expected in matches and not matches[expected](value):
        errors.append(f"{location}: expected {expected}")
        return
    if "const" in spec and (type(value) is not type(spec["const"]) or value != spec["const"]):
        errors.append(f"{location}: must equal {spec['const']!r}")
    if "enum" in spec and value not in spec["enum"]:
        errors.append(f"{location}: must be one of {', '.join(map(str, spec['enum']))}")
    if isinstance(value, str):
        if len(value) < spec.get("minLength", 0) or (spec.get("pattern") == r"\S" and not value.strip()):
            errors.append(f"{location}: must be nonblank")
        if spec.get("format") == "uri":
            try:
                parsed = urlsplit(value)
                if any(character.isspace() for character in value) or not parsed.scheme or not parsed.netloc:
                    errors.append(f"{location}: expected an absolute URL")
            except ValueError:
                errors.append(f"{location}: expected a valid absolute URL")
    if isinstance(value, dict):
        for name in spec.get("required", []):
            if name not in value:
                errors.append(f"{location}.{name}: required")
        properties = spec.get("properties", {})
        if spec.get("additionalProperties") is False:
            for name in value.keys() - properties.keys():
                errors.append(f"{location}.{name}: unknown property")
        for name, child in properties.items():
            if name in value:
                _validate(value[name], child, schema, f"{location}.{name}", errors)
    if isinstance(value, list):
        if len(value) < spec.get("minItems", 0):
            errors.append(f"{location}: must contain at least {spec['minItems']} item(s)")
        if "items" in spec:
            for index, item in enumerate(value):
                _validate(item, spec["items"], schema, f"{location}[{index}]", errors)
    for child in spec.get("allOf", []):
        condition = child.get("if", {})
        conditional_errors: list[str] = []
        _validate(value, condition, schema, location, conditional_errors)
        branch = child.get("then") if not conditional_errors else child.get("else")
        if branch:
            _validate(value, branch, schema, location, errors)


def _unique(values, label: str, errors: list[str]) -> None:
    seen = set()
    for location, value in values:
        if not isinstance(value, str):
            continue
        if value in seen:
            errors.append(f"{location}: duplicate {label} {value!r}")
        seen.add(value)


def validate() -> list[str]:
    errors: list[str] = []
    try:
        principles_schema = json.loads((ROOT / "data/principles.schema.json").read_text(encoding="utf-8"))
        sources_schema = json.loads((ROOT / "data/sources.schema.json").read_text(encoding="utf-8"))
        principles = load_principles()
        sources = load_sources()
        source_data = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return [str(exc)]

    if not isinstance(principles_schema, dict) or not isinstance(sources_schema, dict):
        return ["schema files must contain JSON objects"]
    _validate(principles, principles_schema, principles_schema, "data/principles/*.json", errors)
    _validate(source_data, sources_schema, sources_schema, "data/sources.json", errors)
    if errors:
        return errors

    _unique(((f"data/principles/{p['id']}", p.get("id")) for p in principles), "principle id", errors)
    _unique(((f"data/sources.json:sources[{i}].id", s.get("id")) for i, s in enumerate(sources)), "source id", errors)
    _unique(((f"data/sources.json:sources[{i}].local_path", s.get("local_path")) for i, s in enumerate(sources)), "source path", errors)
    source_by_id = {s.get("id"): s for s in sources}
    for index, source in enumerate(sources):
        path = source.get("local_path", "")
        if isinstance(path, str) and (Path(path).is_absolute() or ".." in Path(path).parts):
            errors.append(f"data/sources.json:sources[{index}].local_path: must stay within the repository")
    for principle in principles:
        pid = principle.get("id", "?")
        if principle.get("strength") == "MUST" and principle.get("evidence_kind") != "normative_standard":
            errors.append(f"principle {pid}: MUST is reserved for normative_standard evidence")
        for citation in principle.get("sources", []):
            source_id = citation.get("source_id")
            source = source_by_id.get(source_id)
            if source is None:
                errors.append(f"principle {pid}: unknown source {source_id!r}")
            elif source.get("evidence_type") == "catalog-description":
                errors.append(f"principle {pid}: catalog-only source {source_id!r} cannot support evidence")

    markdown = []
    for path in sorted((ROOT / "references").rglob("*.md")):
        try:
            markdown.append((path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")))
        except OSError as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    combined = "\n".join(text for _, text in markdown)
    for principle in principles:
        pid = principle.get("id", "")
        if isinstance(pid, str) and pid and not re.search(r"(?<![\w-])" + re.escape(pid) + r"(?![\w-])", combined):
            errors.append(f"principle {pid}: not indexed in references/*.md")
    if not principles:
        errors.append("data/principles: corpus is empty")
    if not sources:
        errors.append("data/sources.json:sources: registry is empty")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate the HCI principle corpus and source registry.")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()
    errors = validate()
    if args.json:
        print(json.dumps({"ok": not errors, "errors": errors}, indent=2))
    elif errors:
        print(f"Validation failed ({len(errors)} error(s)):", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
    else:
        print("Validation passed.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
