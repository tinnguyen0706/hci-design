from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from _retrieval import PLATFORMS
from corpus import ROOT, load_principles, load_sources


KEYWORDS = {
    "$schema", "$id", "$defs", "$ref", "$comment", "title", "description", "default", "examples",
    "deprecated", "type", "const", "enum", "format", "pattern", "minLength", "maxLength", "minimum",
    "maximum", "properties", "required", "additionalProperties", "items", "minItems", "maxItems",
    "uniqueItems", "allOf", "anyOf", "oneOf", "if", "then", "else",
}


def _resolve(schema: dict, pointer: str) -> dict:
    if not pointer.startswith("#/"):
        raise ValueError(f"unsupported schema reference {pointer!r}")
    node = schema
    for part in pointer[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def _unique(values, label: str, errors: list[str]) -> None:
    seen = set()
    for location, value in values:
        if not isinstance(value, str):
            continue
        if value in seen:
            errors.append(f"{location}: duplicate {label} {value!r}")
        seen.add(value)


TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def _type_matches(value, expected) -> bool:
    if isinstance(expected, list):
        return any(TYPES[name](value) for name in expected)
    return TYPES[expected](value)


def _check_schema(spec, location: str, errors: list[str]) -> None:
    """Check each schema at its definition, not once per value or reference."""
    if not isinstance(spec, dict):
        errors.append(f"{location}: schema node must be an object")
        return
    unsupported = sorted(spec.keys() - KEYWORDS)
    if unsupported:
        errors.append(f"{location}: unsupported schema keyword(s) {', '.join(unsupported)}")
    if "type" in spec:
        expected = spec["type"]
        names = expected if isinstance(expected, list) else (expected,)
        if not names or any(not isinstance(name, str) or name not in TYPES for name in names):
            errors.append(f"{location}: unsupported schema type {expected!r}")
    if "pattern" in spec:
        try:
            re.compile(spec["pattern"])
        except (re.error, TypeError) as exc:
            errors.append(f"{location}: invalid schema pattern {spec['pattern']!r} ({exc})")
    for keyword in ("$defs", "properties"):
        for name, child in spec.get(keyword, {}).items():
            _check_schema(child, f"{location}/{keyword}/{name}", errors)
    for keyword in ("items", "if", "then", "else"):
        if keyword in spec:
            _check_schema(spec[keyword], f"{location}/{keyword}", errors)
    if isinstance(spec.get("additionalProperties"), dict):
        _check_schema(spec["additionalProperties"], f"{location}/additionalProperties", errors)
    for keyword in ("allOf", "anyOf", "oneOf"):
        for index, child in enumerate(spec.get(keyword, [])):
            _check_schema(child, f"{location}/{keyword}/{index}", errors)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_string(value: str, spec: dict, location: str, errors: list[str]) -> None:
    if len(value) < spec.get("minLength", 0):
        errors.append(f"{location}: shorter than minLength {spec['minLength']}")
    if "maxLength" in spec and len(value) > spec["maxLength"]:
        errors.append(f"{location}: longer than maxLength {spec['maxLength']}")
    if "pattern" in spec and not re.search(spec["pattern"], value):
        errors.append(f"{location}: does not match pattern {spec['pattern']!r}")
    if spec.get("format") == "uri":
        try:
            parsed = urlsplit(value)
            if any(character.isspace() for character in value) or not parsed.scheme or not parsed.netloc:
                errors.append(f"{location}: expected an absolute URL")
        except ValueError:
            errors.append(f"{location}: expected a valid absolute URL")


def _validate_number(value, spec: dict, location: str, errors: list[str]) -> None:
    if "minimum" in spec and value < spec["minimum"]:
        errors.append(f"{location}: less than minimum {spec['minimum']}")
    if "maximum" in spec and value > spec["maximum"]:
        errors.append(f"{location}: greater than maximum {spec['maximum']}")


def _item_key(value):
    if isinstance(value, dict):
        return frozenset((key, _item_key(item)) for key, item in value.items())
    if isinstance(value, list):
        return tuple(map(_item_key, value))
    if isinstance(value, bool):
        return (bool, value)
    return value


def _validate(value, spec: dict, schema: dict, location: str, errors: list[str]) -> None:
    if "$ref" in spec:
        _validate(value, _resolve(schema, spec["$ref"]), schema, location, errors)
    expected = spec.get("type")
    if expected is not None and not _type_matches(value, expected):
        label = expected if isinstance(expected, str) else " or ".join(expected)
        errors.append(f"{location}: expected {label}")
        return
    if "const" in spec and (type(value) is not type(spec["const"]) or value != spec["const"]):
        errors.append(f"{location}: must equal {spec['const']!r}")
    if "enum" in spec and value not in spec["enum"]:
        errors.append(f"{location}: must be one of {', '.join(map(str, spec['enum']))}")
    if isinstance(value, str):
        _validate_string(value, spec, location, errors)
    if _is_number(value):
        _validate_number(value, spec, location, errors)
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
        if "maxItems" in spec and len(value) > spec["maxItems"]:
            errors.append(f"{location}: must contain at most {spec['maxItems']} item(s)")
        if spec.get("uniqueItems") is True:
            seen = set()
            for index, item in enumerate(value):
                key = _item_key(item)
                if key in seen:
                    errors.append(f"{location}[{index}]: duplicate item (uniqueItems)")
                seen.add(key)
        if "items" in spec:
            for index, item in enumerate(value):
                _validate(item, spec["items"], schema, f"{location}[{index}]", errors)
    for index, child in enumerate(spec.get("allOf", [])):
        _validate(value, child, schema, f"{location}.allOf[{index}]", errors)
    for keyword in ("anyOf", "oneOf"):
        if keyword not in spec:
            continue
        failures = []
        matches = 0
        for index, child in enumerate(spec[keyword]):
            before = len(failures)
            _validate(value, child, schema, f"{location}.{keyword}[{index}]", failures)
            if len(failures) == before:
                matches += 1
                if keyword == "anyOf":
                    break
        if keyword == "anyOf" and not matches:
            errors.append(f"{location}: must match at least one anyOf branch")
        if keyword == "oneOf" and matches != 1:
            errors.append(f"{location}: must match exactly one oneOf branch, matched {matches}")
        if not matches:
            errors.extend(failures)
    if "if" in spec:
        condition_errors = []
        _validate(value, spec["if"], schema, f"{location}.if", condition_errors)
        branch = "else" if condition_errors else "then"
        if branch in spec:
            _validate(value, spec[branch], schema, f"{location}.{branch}", errors)


def validate() -> list[str]:
    errors: list[str] = []
    try:
        principles_schema = json.loads((ROOT / "data/principles.schema.json").read_text(encoding="utf-8"))
        sources_schema = json.loads((ROOT / "data/sources.schema.json").read_text(encoding="utf-8"))
        locations = []
        principles = load_principles(locations=locations)
        sources = load_sources()
        source_data = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return [str(exc)]

    if not isinstance(principles_schema, dict) or not isinstance(sources_schema, dict):
        return ["schema files must contain JSON objects"]
    _check_schema(principles_schema, "data/principles.schema.json#", errors)
    _check_schema(sources_schema, "data/sources.schema.json#", errors)
    if errors:
        return list(dict.fromkeys(errors))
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
    for location, principle in zip(locations, principles):
        pid = principle.get("id", "?")
        if principle.get("strength") == "MUST" and principle.get("evidence_kind") != "normative_standard":
            errors.append(f"principle {pid}: MUST is reserved for normative_standard evidence")
        category = principle.get("category")
        if isinstance(category, str) and any(character.isspace() for character in category):
            errors.append(f"{location}: principle {pid}: category {category!r} must not contain whitespace")
        for index, platform in enumerate(principle.get("platforms", [])):
            if not isinstance(platform, str):
                continue
            if platform != platform.lower():
                errors.append(f"{location}: principle {pid}: platforms[{index}] {platform!r} must be lowercase")
            elif platform not in PLATFORMS:
                errors.append(f"{location}: principle {pid}: platforms[{index}] {platform!r} is not a known platform")
        for citation in principle.get("sources", []):
            source_id = citation.get("source_id")
            source = source_by_id.get(source_id)
            if source is None:
                errors.append(f"principle {pid}: unknown source {source_id!r}")
            elif source.get("evidence_type") == "catalog-description":
                errors.append(f"principle {pid}: catalog-only source {source_id!r} cannot support evidence")

    _check_markdown({record["id"] for record in principles}, errors)
    if not principles:
        errors.append("data/principles: corpus is empty")
    if not sources:
        errors.append("data/sources.json:sources: registry is empty")
    return errors


LINK = re.compile(r"(?:\]\(\s*|^ {0,3}\[[^\]\n]+\]:[ \t]*)(?:<([^>\n]+)>|((?:[^()\s]|\([^()\s]*\))+))", re.M)
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+)$", re.M)
TOKEN = re.compile(r"`([a-z0-9]+(?:-[a-z0-9.]+)+)`")
FILE_SUFFIXES = (".json", ".md", ".py", ".txt")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.S)


def _slug(heading: str) -> str:
    text = "".join(c for c in heading.lower() if c.isalnum() or c in " _-")
    return text.strip().replace(" ", "-")


def _prose(text: str) -> str:
    """Blank fenced blocks and inline code so sample markup is not read as a live link."""
    kept = []
    fence = None
    for line in text.splitlines():
        marker = FENCE.match(line)
        if fence is not None:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            kept.append(line)
    return INLINE_CODE.sub("", "\n".join(kept))


def _check_markdown(ids: set[str], errors: list[str]) -> None:
    references = sorted((ROOT / "references").rglob("*.md"))
    paths = references + sorted((ROOT / "rules").glob("*.md")) + sorted((ROOT / "skills").glob("*/SKILL.md"))
    documents = {}
    for path in paths:
        try:
            documents[path] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    combined = "\n".join(documents.get(path, "") for path in references)
    for pid in sorted(ids):
        if not re.search(r"(?<![\w-])" + re.escape(pid) + r"(?![\w-])", combined):
            errors.append(f"principle {pid}: not indexed in references/*.md")

    families = {pid.partition("-")[0] for pid in ids}
    headings = {}
    for path, text in documents.items():
        relative = path.relative_to(ROOT)
        for token in TOKEN.findall(text):
            if token.endswith(FILE_SUFFIXES) or token.partition("-")[0] not in families:
                continue
            if token not in ids:
                errors.append(f"{relative}: principle ID {token!r} is not in the corpus")
        documents[path] = _prose(text)

    for path, text in documents.items():
        relative = path.relative_to(ROOT)
        for angle, plain in LINK.findall(text):
            raw = angle or plain
            if raw == "#" or raw.lower().startswith(("http:", "https:", "mailto:")):
                continue
            target, _, fragment = raw.partition("#")
            target = unquote(target.partition("?")[0])
            resolved = (path.parent / target).resolve() if target else path
            location = f"{relative}: link {raw!r}"
            if not resolved.exists():
                errors.append(f"{location}: target does not exist")
            elif fragment:
                if resolved not in headings:
                    content = documents.get(resolved)
                    if content is None:
                        try:
                            content = _prose(resolved.read_text(encoding="utf-8"))
                        except (OSError, UnicodeDecodeError) as exc:
                            errors.append(f"{location}: {exc}")
                            continue
                    headings[resolved] = {_slug(title) for title in HEADING.findall(content)}
                if unquote(fragment) not in headings[resolved]:
                    errors.append(f"{location}: fragment #{fragment} matches no heading")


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
