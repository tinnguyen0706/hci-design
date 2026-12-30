from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPECIALISTS = {
    "backend": (),
    "micro": (),
    "checkout": ("interaction", "accessibility", "task-analysis"),
    "hybrid": ("interaction", "accessibility"),
    "research": ("research",),
    "prototype": ("prototyping", "evaluation"),
    "audit": ("evaluation", "accessibility"),
    "navigation": ("information-architecture", "cognition"),
}
COMPANIONS = {"uiux": "ui-ux-pro-max", "antislop": "antislop"}
LIMITS = (
    "Metadata counts UTF-8 bytes of 'name: description' plus LF per visible skill. "
    "File sizes include frontmatter. The HCI selection is illustrative; companion availability "
    "does not imply use. These are not tokens, actual prompt sizes, runtime traces or quality scores."
)


def read_cases() -> dict:
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    if not isinstance(cases, dict) or "checkout" not in cases:
        raise ValueError("cases.json must contain the checkout case")
    for name, case in cases.items():
        if not isinstance(case, dict) or not isinstance(case.get("rubric"), list) or not case["rubric"]:
            raise ValueError(f"invalid rubric for {name}")
        if not all(isinstance(s, str) and s.strip() for s in (case.get("prompt"), *case["rubric"])):
            raise ValueError(f"invalid prompt or rubric for {name}")
    return cases


def _metadata_scalar(value: str, key: str, path: Path) -> str:
    value = value.strip(" \t\r\n")
    if value.startswith(("|", ">")):
        raise ValueError(f"unsupported YAML block scalar for {key}: {path}")
    if value.startswith(('"', "'")):
        match = re.fullmatch(r'''("(?:[^"\\]|\\.)*"|'(?:[^']|'')*')(?:[ \t]+#.*)?''', value)
        if not match:
            raise ValueError(f"invalid quoted {key}: {path}")
        literal = match[1]
        if literal.startswith('"'):
            try:
                value = json.loads(literal)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid double-quoted {key}: {path} ({exc.msg})") from exc
            if re.search(r"[\ud800-\udfff]", value):
                raise ValueError(f"invalid Unicode in {key}: {path}")
        else:
            value = literal[1:-1].replace("''", "'")
    else:
        value = re.split(r"(?:^|[ \t])#", value, maxsplit=1)[0].rstrip(" \t")
        if re.match(r"[\[\]{},&*!%@`]|[-?](?:[ \t]|$)", value) or re.search(r":(?:[ \t]|$)", value):
            raise ValueError(f"unsupported YAML scalar for {key}: {path}")
    if not value.strip() or "\n" in value or "\r" in value:
        raise ValueError(f"invalid {key}: {path}")
    return value


def measure_skill(path: Path, visible: dict[str, int]) -> tuple[str, int]:
    fields = {}
    key = ""
    with path.open(encoding="utf-8") as stream:
        if stream.readline().rstrip() != "---":
            raise ValueError(f"missing frontmatter: {path}")
        for line in stream:
            if line.rstrip() == "---":
                break
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if key in fields and line.startswith((" ", "\t")):
                raise ValueError(f"unsupported multiline {key}: {path}")
            key, _, value = line.partition(":")
            if key not in ("name", "description", "disable-model-invocation"):
                continue
            if key in fields:
                raise ValueError(f"duplicate {key}: {path}")
            fields[key] = _metadata_scalar(value, key, path)
        else:
            raise ValueError(f"unterminated frontmatter: {path}")
    name = fields.get("name")
    disabled = fields.get("disable-model-invocation", "false").lower()
    if not name or "description" not in fields:
        raise ValueError(f"missing {'name' if not name else 'description'}: {path}")
    if disabled not in ("true", "false"):
        raise ValueError(f"invalid disable-model-invocation: {path}")
    if disabled == "false":
        visible[name] = len(f"{name}: {fields['description']}\n".encode("utf-8"))
    return name, path.stat().st_size


def hci_files(root: Path, visible: dict[str, int]) -> dict[str, int]:
    root = root.resolve()
    package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    pi = package.get("pi") if isinstance(package, dict) else None
    paths = pi.get("skills") if isinstance(pi, dict) else None
    if not isinstance(paths, list) or not paths:
        raise ValueError("package.json must list skill directories in pi.skills")
    sizes = {}
    for directory in paths:
        if not isinstance(directory, str) or not directory.strip() or Path(directory).is_absolute():
            raise ValueError("invalid skill directory in package.json pi.skills")
        path = (root / directory / "SKILL.md").resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"skill outside package: {directory}")
        name, size = measure_skill(path, visible)
        if name in sizes:
            raise ValueError(f"duplicate skill: {name}")
        sizes[name] = size
    if "hci-design" not in sizes:
        raise ValueError("missing hci-design router in package.json pi.skills")
    return sizes


def report(args: argparse.Namespace, case: dict) -> dict:
    visible = {}
    companions = {}
    for flag, expected in COMPANIONS.items():
        if args.profile not in (flag, "combined"):
            continue
        directory = getattr(args, flag)
        if directory is None:
            raise ValueError(f"profile {args.profile} requires --{flag} DIR for {expected}")
        name, size = measure_skill(directory / "SKILL.md", visible)
        if name != expected:
            raise ValueError(f"--{flag} requires {expected}, found {name}")
        companions[name] = size

    files = {} if args.profile == "baseline" else hci_files(args.root, visible)
    router = files.pop("hci-design", 0)
    selected = {}
    if args.profile != "baseline" and args.case != "backend":
        selected["hci-design"] = router
        if args.case not in SPECIALISTS:
            raise ValueError(f"no HCI selection defined for {args.case}")
        for suffix in SPECIALISTS[args.case]:
            name = f"hci-{suffix}"
            if name not in files:
                raise ValueError(f"missing {name} in package.json pi.skills")
            selected[name] = files[name]
    return {
        "case": args.case,
        "profile": args.profile,
        "prompt": case["prompt"],
        "rubric": case["rubric"],
        "visible_metadata_bytes": visible,
        "metadata_bytes": sum(visible.values()),
        "router_bytes": router,
        "specialist_bytes": files,
        "deferred_bytes": sum(files.values()),
        "companion_bytes": companions,
        "selected_hci": selected,
        "selected_hci_bytes": sum(selected.values()),
        "limits": LIMITS,
    }


def print_report(data: dict) -> None:
    print(f"Case: {data['case']} | Profile: {data['profile']}")
    print(f"Prompt: {data['prompt']}\nRubric:")
    for item in data["rubric"]:
        print(f"  - {item}")
    print(f"Visible metadata: {data['metadata_bytes']} bytes")
    for name, size in data["visible_metadata_bytes"].items():
        print(f"  {name}: {size}")
    print(f"Available HCI router: {data['router_bytes']} bytes")
    print(f"Deferred specialists: {data['deferred_bytes']} bytes")
    for name, size in data["specialist_bytes"].items():
        print(f"  {name}: {size}")
    print("Available companions (bytes):" if data["companion_bytes"] else "Available companions: none")
    for name, size in data["companion_bytes"].items():
        print(f"  {name}: {size}")
    print(f"Illustrative HCI selection: {data['selected_hci_bytes']} bytes ({', '.join(data['selected_hci']) or 'none'})")
    print(f"Limits: {data['limits']}")


def main() -> int:
    cases = read_cases()
    parser = argparse.ArgumentParser(description="Compare offline skill sizes and print a scenario for manual evaluation.")
    parser.add_argument("--root", type=Path, default=HERE.parent, help="repository or unpacked package directory")
    parser.add_argument("--case", choices=cases, default="checkout")
    parser.add_argument("--profile", choices=("baseline", "hci", *COMPANIONS, "combined"), default="hci")
    for flag, name in COMPANIONS.items():
        parser.add_argument(f"--{flag}", type=Path, metavar="DIR", help=f"{name} directory containing SKILL.md")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print the full report as JSON")
    output.add_argument("--prompt-only", action="store_true", help="emit the exact prompt without reading any skills")
    args = parser.parse_args()
    case = cases[args.case]
    if args.prompt_only:
        sys.stdout.buffer.write(case["prompt"].encode("utf-8"))
    else:
        data = report(args, case)
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            print_report(data)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(f"benchmark: {exc}")
