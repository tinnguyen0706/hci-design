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
    if not isinstance(pointer, str) or not pointer.startswith("#/"):
        raise ValueError(f"unsupported schema reference {pointer!r}")
    node = schema
    for part in pointer[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            raise ValueError(f"unresolved schema reference {pointer!r}")
        node = node[part]
    if not isinstance(node, dict):
        raise ValueError(f"schema reference {pointer!r} does not point to an object")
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
    "integer": lambda v: not isinstance(v, bool) and (
        isinstance(v, int) or (isinstance(v, float) and v.is_integer())
    ),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def _type_matches(value, expected) -> bool:
    if isinstance(expected, list):
        return any(TYPES[name](value) for name in expected)
    return TYPES[expected](value)


def _check_schema(spec, location: str, errors: list[str], root=None, seen=None) -> None:
    """Check each schema at its definition, not once per value or reference."""
    if not isinstance(spec, dict):
        errors.append(f"{location}: schema node must be an object")
        return
    if root is None:
        root = spec
        seen = set()
    if id(spec) in seen:
        return
    seen.add(id(spec))
    if "$ref" in spec:
        try:
            target = _resolve(root, spec["$ref"])
            target_location = location.split("#", 1)[0] + spec["$ref"]
            _check_schema(target, target_location, errors, root, seen)
        except (TypeError, ValueError) as exc:
            errors.append(f"{location}: {exc}")
    unsupported = sorted(spec.keys() - KEYWORDS)
    if unsupported:
        errors.append(f"{location}: unsupported schema keyword(s) {', '.join(unsupported)}")
    if "type" in spec:
        expected = spec["type"]
        names = expected if isinstance(expected, list) else (expected,)
        if not names or any(not isinstance(name, str) or name not in TYPES for name in names):
            errors.append(f"{location}: unsupported schema type {expected!r}")
        elif len(names) != len(set(names)):
            errors.append(f"{location}/type: expected unique entries")
    if "pattern" in spec:
        try:
            re.compile(spec["pattern"])
        except (re.error, TypeError) as exc:
            errors.append(f"{location}: invalid schema pattern {spec['pattern']!r} ({exc})")
    if "enum" in spec and (not isinstance(spec["enum"], list) or not spec["enum"]):
        errors.append(f"{location}/enum: expected a nonempty array")
    if "required" in spec and (
        not isinstance(spec["required"], list)
        or any(not isinstance(name, str) for name in spec["required"])
    ):
        errors.append(f"{location}/required: expected an array of strings")
    elif "required" in spec and len(spec["required"]) != len(set(spec["required"])):
        errors.append(f"{location}/required: expected unique entries")
    for keyword in ("minLength", "maxLength", "minItems", "maxItems"):
        if keyword in spec and (
            not TYPES["integer"](spec[keyword]) or spec[keyword] < 0
        ):
            errors.append(f"{location}/{keyword}: expected a nonnegative integer")
    for keyword in ("minimum", "maximum"):
        if keyword in spec and not _is_number(spec[keyword]):
            errors.append(f"{location}/{keyword}: expected a number")
    if "uniqueItems" in spec and not isinstance(spec["uniqueItems"], bool):
        errors.append(f"{location}/uniqueItems: expected a boolean")
    if "format" in spec and spec["format"] != "uri":
        errors.append(f"{location}/format: unsupported schema format {spec['format']!r}")
    for keyword in ("$defs", "properties"):
        children = spec.get(keyword, {})
        if not isinstance(children, dict):
            errors.append(f"{location}/{keyword}: expected an object")
            continue
        for name, child in children.items():
            _check_schema(child, f"{location}/{keyword}/{name}", errors, root, seen)
    for keyword in ("items", "if", "then", "else"):
        if keyword in spec:
            _check_schema(spec[keyword], f"{location}/{keyword}", errors, root, seen)
    if "additionalProperties" in spec:
        additional = spec["additionalProperties"]
        if isinstance(additional, dict):
            _check_schema(additional, f"{location}/additionalProperties", errors, root, seen)
        elif not isinstance(additional, bool):
            errors.append(f"{location}/additionalProperties: expected a boolean or schema object")
    for keyword in ("allOf", "anyOf", "oneOf"):
        children = spec.get(keyword, [])
        if not isinstance(children, list) or (keyword in spec and not children):
            errors.append(f"{location}/{keyword}: expected a nonempty array")
            continue
        for index, child in enumerate(children):
            _check_schema(child, f"{location}/{keyword}/{index}", errors, root, seen)


def _check_cycles(spec, location, errors, root, active, checked):
    identity = id(spec)
    if identity in active:
        errors.append(f"{location}: recursive schema reference is not supported")
        return
    if identity in checked:
        return
    active.add(identity)
    if "$ref" in spec:
        _check_cycles(_resolve(root, spec["$ref"]), f"{location}/$ref", errors, root, active, checked)
    for keyword in ("$defs", "properties"):
        for name, child in spec.get(keyword, {}).items():
            _check_cycles(child, f"{location}/{keyword}/{name}", errors, root, active, checked)
    for keyword in ("items", "if", "then", "else", "additionalProperties"):
        child = spec.get(keyword)
        if isinstance(child, dict):
            _check_cycles(child, f"{location}/{keyword}", errors, root, active, checked)
    for keyword in ("allOf", "anyOf", "oneOf"):
        for index, child in enumerate(spec.get(keyword, [])):
            _check_cycles(child, f"{location}/{keyword}/{index}", errors, root, active, checked)
    active.remove(identity)
    checked.add(identity)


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
    if "const" in spec and _item_key(value) != _item_key(spec["const"]):
        errors.append(f"{location}: must equal {spec['const']!r}")
    if "enum" in spec and all(_item_key(value) != _item_key(choice) for choice in spec["enum"]):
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
        additional = spec.get("additionalProperties", True)
        for name in value.keys() - properties.keys():
            if additional is False:
                errors.append(f"{location}.{name}: unknown property")
            elif isinstance(additional, dict):
                _validate(value[name], additional, schema, f"{location}.{name}", errors)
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
    _check_cycles(principles_schema, "data/principles.schema.json#", errors, principles_schema, set(), set())
    _check_cycles(sources_schema, "data/sources.schema.json#", errors, sources_schema, set(), set())
    if errors:
        return list(dict.fromkeys(errors))
    try:
        _validate(principles, principles_schema, principles_schema, "data/principles/*.json", errors)
        _validate(source_data, sources_schema, sources_schema, "data/sources.json", errors)
    except ValueError as exc:
        errors.append(str(exc))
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
        if isinstance(category, str) and not (
            re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", category)
            or re.fullmatch(r"wcag-\d+(?:\.\d+)?-A{1,3}", category)
        ):
            errors.append(f"{location}: principle {pid}: invalid category {category!r}")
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
TOKEN = re.compile(r"(?<!`)`([a-z0-9]+(?:-[a-z0-9.]+)+)`(?!`)")
FILE_SUFFIXES = (".json", ".md", ".py", ".txt")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", re.S)


def _slug(heading: str) -> str:
    text = "".join(c for c in heading.lower() if c.isalnum() or c in " _-")
    return text.strip().replace(" ", "-")


def _without_fences(text: str) -> str:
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
    return "\n".join(kept)


def _prose(text: str) -> str:
    """Blank fenced blocks and inline code so sample markup is not read as a live link."""
    return INLINE_CODE.sub("", _without_fences(text))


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
    raw_documents = documents.copy()
    for path, text in documents.items():
        relative = path.relative_to(ROOT)
        for token in TOKEN.findall(_without_fences(text)):
            if token.endswith(FILE_SUFFIXES) or token.partition("-")[0] not in families:
                continue
            if token not in ids:
                errors.append(f"{relative}: principle ID {token!r} is not in the corpus")
        documents[path] = _prose(text)

    for path, text in documents.items():
        relative = path.relative_to(ROOT)
        for angle, plain in LINK.findall(text):
            raw = angle or plain
            if raw == "#" or raw.lower().startswith(("http:", "https:", "mailto:", "skill:")):
                continue
            target, _, fragment = raw.partition("#")
            target = unquote(target.partition("?")[0])
            resolved = (path.parent / target).resolve() if target else path
            location = f"{relative}: link {raw!r}"
            if not resolved.exists():
                errors.append(f"{location}: target does not exist")
            elif fragment:
                if resolved not in headings:
                    content = raw_documents.get(resolved)
                    if content is None:
                        try:
                            content = resolved.read_text(encoding="utf-8")
                        except (OSError, UnicodeDecodeError) as exc:
                            errors.append(f"{location}: {exc}")
                            continue
                    counts = {}
                    anchors = set()
                    for title in HEADING.findall(_without_fences(content)):
                        slug = _slug(title)
                        suffix = counts.get(slug, 0)
                        anchor = f"{slug}-{suffix}" if suffix else slug
                        while anchor in anchors:
                            suffix += 1
                            anchor = f"{slug}-{suffix}"
                        counts[slug] = suffix + 1
                        anchors.add(anchor)
                    headings[resolved] = anchors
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
