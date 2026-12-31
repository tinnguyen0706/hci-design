from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read_json(path: Path):
    try:
        with path.open(encoding="utf-8") as stream:
            return json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc


def _unique(records: list[dict], key: str, label: str, location: str) -> None:
    seen = set()
    for index, record in enumerate(records):
        value = record.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{location}[{index}]: missing nonblank {key}")
        if value in seen:
            raise ValueError(f"{location}[{index}]: duplicate {label} {value!r}")
        seen.add(value)


def load_principles(*, locations=None) -> list[dict]:
    records = []
    paths = sorted((ROOT / "data" / "principles").glob("*.json"))
    if not paths:
        raise ValueError("data/principles: corpus is empty")
    for path in paths:
        batch = _read_json(path)
        location = path.relative_to(ROOT).as_posix()
        if not isinstance(batch, list):
            raise ValueError(f"{location}: expected an array")
        for index, record in enumerate(batch):
            if not isinstance(record, dict):
                raise ValueError(f"{location}[{index}]: expected an object")
            records.append(record)
            if locations is not None:
                locations.append(f"{location}[{index}]")
    _unique(records, "id", "principle id", "data/principles/*.json")
    if not records:
        raise ValueError("data/principles: corpus is empty")
    return records


def load_sources() -> list[dict]:
    data = _read_json(ROOT / "data" / "sources.json")
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        raise ValueError("data/sources.json: expected an object with a sources array")
    records = data["sources"]
    if any(not isinstance(record, dict) for record in records):
        raise ValueError("data/sources.json: each source must be an object")
    _unique(records, "id", "source id", "data/sources.json:sources")
    _unique(records, "local_path", "source path", "data/sources.json:sources")
    if not records:
        raise ValueError("data/sources.json:sources: registry is empty")
    return records
