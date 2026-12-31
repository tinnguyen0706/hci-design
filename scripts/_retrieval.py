"""Shared selection and rendering for the principle retrieval commands."""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from functools import cache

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
    "onboarding": {"introduc", "introduce", "introduction", "unfamiliar", "permission", "teach", "help"},
    "settings": {"setting", "option", "control", "choice", "switch"},
    "preferences": {"setting", "option", "control", "choice", "switch"},
    "configuration": {"setting", "option", "control", "choice", "switch"},
    "dashboard": {"status", "summary", "collection", "progress"},
    "search": {"find", "query", "input", "filter"},
    "filter": {"narrow", "refine", "search", "choice", "option"},
    "pagination": {"page", "collection", "list", "scroll"},
    "table": {"grid", "column", "row", "record", "data"},
    "dialog": {"modal", "alertdialog", "focus", "interrupt"},
    "notification": {"alert", "status", "announce", "announcement", "message", "feedback"},
    "toast": {"alert", "status", "announce", "announcement", "message", "feedback"},
    "tooltip": {"hint", "description", "popup", "text-alternative"},
    "menu": {"menuitem", "dropdown", "command", "navigation"},
    "navigation": {"menu", "tab", "breadcrumb", "link", "sidebar", "hierarchy", "structure", "list", "orientation"},
    "empty-state": {"empty", "placeholder", "collection"},
    "upload": {"file", "input", "attachment"},
    "wizard": {"step", "progress", "sequence"},
    "theme": {"color", "contrast", "typography"},
    "responsive": {"layout", "window", "size", "orientation"},
    "localization": {"language", "translation", "direction", "rtl"},
    "help": {"documentation", "support", "guidance", "instruction"},
    "toolbar": {"action", "control", "button"},
    "shortcut": {"keyboard", "key", "focus"},
}
# These alias targets appear so widely across the corpus that expanding onto them signals
# nothing about a specific task.
GENERIC_ALIAS_TARGETS = frozenset({
    "find", "input", "help", "support", "key", "keys", "control", "action",
    "description", "review", "confirm", "page", "data", "file", "record",
    "model", "task", "information", "design", "web", "interface", "user",
    "element", "button", "guidance", "instruction", "feedback",
})
# Function words carry no topical signal.
FUNCTION_WORDS = frozenset("""
    a an and are as at be been but by can did do does for from had has have how if in
    into is it its may must no not of on onto or our should so than that the their them
    then there these they this those to upon was were what when where which while who why
    will with would you your also any each every only some such very via per both all most
    more less other another one two use used using my me we us s t
""".split())
# A token present in more than 12% of the corpus is too diffuse to expand on.
DIFFUSE_LIMIT = 0.12
# A generic target only expands while it is still rare, so it needs a stricter bar than the
# general one: `payment`, `status`, and `recovery` carry a checkout, dashboard, or sign-in task
# to the records that describe it, while `find`, `choice`, and `input` would drag whole
# neighbourhoods of the corpus into an unrelated query.
GENERIC_LIMIT = 0.04
PLATFORMS = {
    "web", "mobile", "desktop", "tui", "ios", "ipados", "android", "macos",
    "watchos", "visionos", "tvos", "physical",
}
LEVELS = {"A": 1, "AA": 2, "AAA": 3}
WORD = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")


def parser(command, description, *, query=False, task_options=False):
    result = argparse.ArgumentParser(description=description)
    if query:
        result.add_argument("query", help="words describing the task or design question")
    result.add_argument("--platform", type=normalize, choices=sorted(PLATFORMS))
    result.add_argument("--framework", type=normalize, choices=("material-web", "compose"))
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
    if platforms and platforms.isdisjoint(map(normalize, record["platforms"])):
        return False
    category = normalize(record["category"])
    if category == "material-web" and args.framework != "material-web":
        return False
    if args.platform == "android" and args.framework != "compose":
        scope = " ".join(record["applies_when"])
        recommendation = record["recommendation"].split(". ", 1)[0]
        if re.search(r"\bcompose\b", normalize(scope + " " + recommendation)):
            return False
        details = " ".join((*record["verification"], *record["exceptions"]))
        if re.search(r"\bonly (?:in |for )?(?:jetpack )?compose\b", normalize(details)):
            return False
    if args.level:
        match = re.fullmatch(r"wcag-\d+(?:\.\d+)?-(a{1,3})", category)
        if match and len(match.group(1)) > LEVELS[args.level]:
            return False
    return True


def normalize(text):
    """Fold case and diacritics so `prägnanz` and `pragnanz` compare equal."""
    if text.isascii():
        return text.lower()
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(character for character in decomposed if not unicodedata.combining(character))


def stem(token):
    """Strip a light inflectional suffix, repeating until the token stops changing."""
    for _ in range(3):
        if token.endswith("ies") and len(token) > 4:
            token = token[:-3] + "y"
        elif token.endswith(("ches", "shes", "xes", "ses")):
            token = token[:-2]
        elif token.endswith("s") and len(token) > 3 and not token.endswith(("ss", "us", "is")):
            token = token[:-1]
        elif token.endswith("ing") and len(token) > 5:
            token = token[:-3]
        elif token.endswith("ed") and len(token) > 4:
            token = token[:-2]
        else:
            break
    return token


def terms(text):
    """Keep both the words in a phrase and its compound form."""
    text = normalize(text)
    raw = set(WORD.findall(text))
    raw.update(PHRASES[match[0]] for match in PHRASE.finditer(text))
    return raw | {stem(token) for token in raw}


def _topical(tokens, *, digits=True):
    return {token for token in tokens if token not in FUNCTION_WORDS and (digits or not token.isdigit())}


PHRASES = {"sign in": "sign-in", "log in": "login", "check out": "checkout"}
for _key, _values in ALIASES.items():
    for _alias in (_key, *_values):
        _phrase = normalize(_alias).replace("-", " ")
        if " " in _phrase:
            PHRASES[_phrase] = _phrase.replace(" ", "-")
PHRASE = re.compile(r"\b(?:" + "|".join(map(re.escape, PHRASES)) + r")\b")

_ALIAS_INDEX = None
_DOCUMENT_FREQUENCY = None


def _alias_index():
    """Map each alias form to the synonyms any of its groups share."""
    global _ALIAS_INDEX
    if _ALIAS_INDEX is None:
        index = {}
        for key, values in ALIASES.items():
            synonyms = set()
            for value in values:
                token = "-".join(WORD.findall(normalize(value).replace("-", " ")))
                synonyms.update((token, stem(token)))
            synonyms = _topical(synonyms, digits=False)
            for form in (key, *values):
                token = "-".join(WORD.findall(normalize(form).replace("-", " ")))
                for variant in (token, stem(token)):
                    index.setdefault(variant, set()).update(synonyms)
        _ALIAS_INDEX = index
    return _ALIAS_INDEX


def _document_frequency():
    """Count, once, how many records each token occurs in."""
    global _DOCUMENT_FREQUENCY
    if _DOCUMENT_FREQUENCY is None:
        records = load_principles()
        counts = Counter()
        for record in records:
            text = " ".join((
                record["id"],
                record["name"],
                record["category"],
                *record["applies_when"],
                record["recommendation"],
                *record["exceptions"],
                *record["verification"],
            ))
            counts.update(terms(text))
        _DOCUMENT_FREQUENCY = (counts, len(records))
    return _DOCUMENT_FREQUENCY


@cache
def _stopwords():
    counts, total = _document_frequency()
    return frozenset(token for token, count in counts.items() if count * 2 > total)


def alias_terms(found):
    """Expand query terms by one alias hop, dropping targets too common to discriminate."""
    counts, total = _document_frequency()
    index = _alias_index()
    expanded = set()
    for token in _topical(found, digits=False):
        for candidate in index.get(token, ()):
            if candidate in FUNCTION_WORDS or candidate.isdigit():
                continue
            limit = GENERIC_LIMIT if candidate in GENERIC_ALIAS_TARGETS else DIFFUSE_LIMIT
            if counts.get(candidate, 0) > limit * total:
                continue
            expanded.add(candidate)
    return expanded - found


def _contains(haystack, phrase):
    """Word-boundary phrase test; a plain substring test lets `search` match `research`."""
    return re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", haystack) is not None


def score(record, query):
    stopwords = _stopwords()
    query_terms = _topical(terms(query) - stopwords, digits=False)
    if not query_terms:
        return 0
    alias = alias_terms(query_terms) - stopwords
    qtext = normalize(query).strip()
    phrase = " ".join(WORD.findall(PHRASE.sub(lambda match: PHRASES[match[0]], qtext)))
    fields = {
        "id": normalize(record["id"]),
        "name": normalize(record["name"]),
        "category": normalize(record["category"]).replace("-", " "),
        "scope": normalize(" ".join(record["applies_when"])),
        "body": normalize(" ".join((record["recommendation"], *record["exceptions"], *record["verification"]))),
    }
    id_words = _topical(terms(fields["id"]) - stopwords)
    name_words = _topical(terms(fields["name"]) - stopwords)
    category_words = _topical(terms(fields["category"]) - stopwords)
    scope_words = _topical(terms(fields["scope"]) - stopwords)
    body_words = _topical(terms(fields["body"]) - stopwords)
    title_words = id_words | name_words
    literal_title_words = title_words | _topical(terms(fields["id"].replace("-", " ")) - stopwords)
    score_value = 0
    if qtext == fields["id"] or qtext == fields["name"]:
        score_value += 120
    if len([word for word in WORD.findall(qtext) if word not in FUNCTION_WORDS and not word.isdigit()]) >= 2:
        if _contains(fields["id"], phrase) or _contains(fields["name"], phrase):
            score_value += 45
        if _contains(fields["scope"], phrase):
            score_value += 26
        if _contains(fields["category"], phrase):
            score_value += 12
    score_value += (
        9 * len(query_terms & literal_title_words)
        + 7 * len(query_terms & category_words)
        + 5 * len(query_terms & scope_words)
        + 2 * len(query_terms & body_words)
    )
    # An alias found only in body prose doesn't signal relevance because
    # common synonyms occur across unrelated records.
    return score_value + (
        6 * len(alias & title_words)
        + 5 * len(alias & category_words)
        + 3 * len(alias & scope_words)
    )


def select(query, args, *, mode="search"):
    unscoped_search = mode == "search" and not args.platform and not args.framework
    minimum = 3 if mode == "recommend" else 1
    ranked = []
    records = load_principles()
    qtext = normalize(query).strip()
    if re.fullmatch(r"wcag-(?:\d+\.\d+-)?\d+\.\d+\.\d+", qtext) and not any(
        normalize(record["id"]) == qtext for record in records
    ):
        return []
    for record in records:
        if not applicable(record, args, unscoped_search=unscoped_search):
            continue
        value = score(record, query)
        if value >= minimum:
            ranked.append((value, record))
    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [record for _, record in ranked[:args.limit]]


def add_citations(record):
    return ", ".join(f'{source["source_id"]} ({source["section"]})' for source in record["sources"])


def render(records, *, json_output=False, checklist=False):
    if json_output:
        if checklist:
            records = [
                dict(record, checklist=[f"[ ] {item}" for item in record["verification"]])
                for record in records
            ]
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
