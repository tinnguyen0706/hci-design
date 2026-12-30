"""Shared selection and rendering for the principle retrieval commands."""

import argparse
import json
import re
import sys

from corpus import load_principles


ALIASES = {
    "sign-in": {"login", "authentication", "credentials", "password", "account access"},
    "login": {"sign-in", "authentication", "credentials", "password", "account access"},
    "authentication": {"login", "sign-in", "credentials", "password", "account access", "recovery"},
    "checkout": {"payment", "purchase", "transaction", "cart"},
    "payment": {"checkout", "purchase", "transaction"},
    "transaction": {"checkout", "payment", "purchase"},
    "destructive": {"delete", "deletion", "remove", "irreversible", "consequential"},
    "delete": {"destructive", "deletion", "remove", "irreversible", "consequential"},
    "confirmation": {"review", "confirm", "consequential", "error prevention"},
    "keyboard": {"focus", "tab", "shortcuts", "input"},
    "modal": {"dialog", "confirmation", "focus", "keyboard"},
    "undo": {"reversal", "recovery", "cancel", "restore"},
    "error": {"failure", "recovery", "invalid", "retry"},
    "recovery": {"error", "restore", "retry", "resume"},
    "form": {"input", "fields", "validation", "error"},
}
PLATFORMS = {"web", "mobile", "desktop", "tui", "ios", "ipados", "android", "macos"}
LEVELS = {"A": 1, "AA": 2, "AAA": 3}
WORD = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")


def parser(command, description, *, query=False, task_options=False):
    result = argparse.ArgumentParser(description=description)
    if query:
        result.add_argument("query", help="words describing the task or design question")
    result.add_argument("--platform", type=str.lower, choices=sorted(PLATFORMS))
    result.add_argument("--framework", type=str.lower, choices=("material-web", "compose"))
    result.add_argument("--level", choices=("A", "AA", "AAA"))
    if task_options:
        result.add_argument("--task", help="user task")
        result.add_argument("--component", help="optional interface element")
    result.add_argument("--limit", type=positive_int, default=5, metavar="N")
    result.add_argument("--json", action="store_true", help="print selected complete records as JSON")
    result.set_defaults(command=command)
    return result


def positive_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a positive integer") from None
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def fail(parser_obj, message):
    parser_obj.error(message)


def validate(args, parser_obj, *, recommendation=False):
    if args.platform:
        args.platform = args.platform.lower()
    task = getattr(args, "task", None)
    component = getattr(args, "component", None)
    if task is not None and not task.strip():
        fail(parser_obj, "--task must not be blank")
    if component is not None and not component.strip():
        fail(parser_obj, "--component must not be blank")
    if recommendation and not task:
        fail(parser_obj, "--task is required")
    if recommendation and not args.platform:
        fail(parser_obj, "--platform is required")
    if args.framework == "material-web" and args.platform != "web":
        fail(parser_obj, "--framework material-web requires --platform web")
    if args.framework == "compose" and args.platform != "android":
        fail(parser_obj, "--framework compose requires --platform android")
    if args.level and args.platform != "web":
        fail(parser_obj, "--level is available only with --platform web")


def platform_scope(platform):
    return {
        "ios": {"ios", "mobile"},
        "ipados": {"ipados", "mobile"},
        "android": {"android", "mobile"},
        "macos": {"macos", "desktop"},
    }.get(platform, {platform} if platform else None)


def applicable(record, args, *, unscoped_search=False):
    if unscoped_search:
        return True
    platforms = platform_scope(args.platform)
    if platforms and not platforms.intersection(p.lower() for p in record["platforms"]):
        return False
    category = record["category"].lower()
    if category == "material-web" and args.framework != "material-web":
        return False
    if args.platform == "android" and args.framework != "compose":
        condition = " ".join(record["applies_when"]).lower()
        if "compose" in condition or "jetpack compose" in condition:
            return False
    if args.level:
        match = re.fullmatch(r"wcag-\d+(?:\.\d+)?-(a{1,3})", category)
        if match and len(match.group(1)) > LEVELS[args.level]:
            return False
    return True


def terms(text):
    text = text.lower()
    for phrase, canonical in (("sign in", "sign-in"), ("log in", "login"), ("check out", "checkout")):
        text = re.sub(rf"\b{phrase}\b", canonical, text)
    return set(WORD.findall(text))


def expand(text):
    found = terms(text)
    expanded = set(found)
    for term in found:
        expanded.update(terms(" ".join(ALIASES.get(term, ()))))
    # Multiword synonyms are also matched as phrases in the raw text.
    return found, expanded


def score(record, query):
    raw = query.lower().strip()
    phrase = " ".join(WORD.findall(raw))
    query_terms, expanded = expand(query)
    fields = {
        "id": record["id"].lower(),
        "name": record["name"].lower(),
        "category": record["category"].lower().replace("-", " "),
        "scope": " ".join(record["applies_when"]).lower(),
        "body": " ".join((record["recommendation"], *record["exceptions"], *record["verification"])).lower(),
    }
    id_words = terms(fields["id"])
    name_words = terms(fields["name"])
    scope_words = terms(fields["scope"])
    category_words = terms(fields["category"])
    body_words = terms(fields["body"])
    score_value = 0
    if raw == fields["id"] or raw == fields["name"]:
        score_value += 120
    if phrase and (phrase in fields["id"] or phrase in fields["name"]):
        score_value += 45
    if phrase and phrase in fields["scope"]:
        score_value += 26
    if phrase and phrase in fields["category"]:
        score_value += 12
    score_value += 9 * len(expanded & (id_words | name_words))
    score_value += 7 * len(expanded & category_words)
    score_value += 5 * len(expanded & scope_words)
    score_value += 2 * len(expanded & body_words)
    score_value += 5 * len(query_terms & (id_words | name_words))
    # A synonym match must be supported by the record's task applicability, not a lone body mention.
    if expanded - query_terms and (expanded - query_terms) & scope_words:
        score_value += 3
    return score_value


def select(query, args, *, mode="search"):
    unscoped_search = mode == "search" and not args.platform and not args.framework
    records = [
        record for record in load_principles()
        if applicable(record, args, unscoped_search=unscoped_search)
    ]
    ranked = [(score(record, query), record) for record in records]
    if mode == "search":
        ranked = [(value, record) for value, record in ranked if value > 0]
    else:
        # User tasks commonly lack exact principle vocabulary; prefer task/recovery guidance.
        ranked = [(value + generic_relevance(record, query), record) for value, record in ranked]
        ranked = [(value, record) for value, record in ranked if value >= 5]
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [record for _, record in ranked[:args.limit]]


def generic_relevance(record, query):
    """Lift cross-task guidance only when its stated scope fits the user's task."""
    query_terms = terms(query)
    context = " ".join(record["applies_when"]).lower()
    anchors = {
        "authentication": {"task", "error", "recovery", "information", "action"},
        "login": {"task", "error", "recovery", "information", "action"},
        "sign-in": {"task", "error", "recovery", "information", "action"},
        "checkout": {"transaction", "financial", "action", "error", "task"},
        "payment": {"transaction", "financial", "action", "error", "task"},
        "destructive": {"delete", "action", "error", "change", "task"},
        "delete": {"delete", "action", "error", "change", "task"},
    }
    task_tokens = set().union(*(anchors.get(term, set()) for term in query_terms))
    return 8 if task_tokens & terms(context) else 0


def add_citations(record):
    return ", ".join(f'{source["source_id"]} ({source["section"]})' for source in record["sources"])


def render(records, *, json_output=False, checklist=False):
    if json_output:
        print(json.dumps(records, ensure_ascii=False, indent=2))
        return
    for record in records:
        print(f'{record["id"]} — {record["name"]} [{record["strength"]}]')
        print(f'  Applies when: {"; ".join(record["applies_when"])}')
        if checklist:
            print(f'  {record["recommendation"]}')
            for item in record["verification"]:
                print(f"  [ ] {item}")
            if record["exceptions"]:
                print(f'  Exceptions: {"; ".join(record["exceptions"])}')
        else:
            print(f'  {record["recommendation"]}')
            if record["exceptions"]:
                print(f'  Exceptions: {"; ".join(record["exceptions"])}')
            print(f'  Verify: {"; ".join(record["verification"])}')
        print(f'  Sources: {add_citations(record)}')


def run(args, parser_obj, *, recommendation=False, checklist=False):
    validate(args, parser_obj, recommendation=recommendation)
    query = args.query if hasattr(args, "query") else " ".join(
        value for value in (getattr(args, "task", "") or "", getattr(args, "component", "") or "") if value
    )
    if not query.strip():
        fail(parser_obj, "query must not be blank")
    try:
        records = select(query, args, mode="recommend" if recommendation else "search")
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1
    render(records, json_output=args.json, checklist=checklist)
    return 0
