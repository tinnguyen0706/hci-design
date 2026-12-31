import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
PYTHON = sys.executable


class CliTests(unittest.TestCase):
    def run_cli(self, script, *args, cwd=ROOT):
        return subprocess.run(
            [PYTHON, str(script), *args],
            cwd=cwd,
            text=True,
            capture_output=True,
            check=False,
        )

    def search(self, *args):
        return self.run_cli(SCRIPTS / "search.py", *args)

    def records(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_unfiltered_search_spans_frameworks_and_exact_compose_id(self):
        result = self.records(self.search("material-android-compose-interaction-feedback", "--json"))
        self.assertEqual(result[0]["id"], "material-android-compose-interaction-feedback")

        result = self.records(self.search("wcag-3.1.3", "--json"))
        self.assertEqual(result[0]["id"], "wcag-3.1.3")
        self.assertGreater(len(result), 1)

    def test_search_affordance_finds_interaction_guidance(self):
        records = self.records(self.search("affordance", "--json"))
        self.assertIn("interaction-affordances-and-signifiers", {record["id"] for record in records})

    def test_search_folds_diacritics(self):
        records = self.records(self.search("pragnanz", "--json"))
        self.assertEqual(records[0]["id"], "law-of-prägnanz")

    def test_search_keeps_words_in_phrases(self):
        for phrase, minimum in (("empty state", 3), ("account access", 1), ("check out", 1), ("log in", 1)):
            with self.subTest(phrase=phrase):
                records = self.records(self.search(phrase, "--platform", "web", "--json"))
                self.assertGreaterEqual(len(records), minimum)


    def test_search_empty_state_finds_platform_collection_guidance(self):
        for platform, expected in (("ios", "apple-hig-lists-and-tables"), ("android", "material-android-list-detail-continuity")):
            for phrase in ("empty-state", "empty state"):
                with self.subTest(platform=platform, phrase=phrase):
                    records = self.records(self.search(phrase, "--platform", platform, "--json"))
                    self.assertIn(expected, {record["id"] for record in records})

    def test_search_authentication_aliases_without_bare_access(self):
        for query in ("sign in", "sign-in", "credential"):
            with self.subTest(query=query):
                records = self.records(self.search(query, "--platform", "web", "--json"))
                self.assertTrue({"wcag-3.3.8", "wcag-3.3.9"}.issubset(record["id"] for record in records))
        records = self.records(self.search("access", "--json"))
        self.assertTrue({"wcag-3.3.8", "wcag-3.3.9"}.isdisjoint(record["id"] for record in records))

    def test_search_singular_preference_finds_switch(self):
        records = self.records(self.search("preference", "--platform", "web", "--json"))
        self.assertIn("apg-switch", {record["id"] for record in records})

    def test_search_ranks_exact_hyphenated_name_first(self):
        records = self.records(self.search("Re-authenticating", "--json"))
        self.assertEqual(records[0]["id"], "wcag-2.2.5")

    def test_search_rejects_unknown_wcag_id(self):
        self.assertEqual(self.records(self.search("wcag-1.2.99", "--json")), [])
        records = self.records(self.search("wcag-3.1.3", "--json"))
        self.assertEqual(records[0]["id"], "wcag-3.1.3")

    def test_search_scopes_compose_only_graphics_to_compose(self):
        query = "material-android-accessible-graphics"
        self.assertEqual(self.records(self.search(query, "--platform", "android", "--json")), [])
        records = self.records(self.search(query, "--platform", "android", "--framework", "compose", "--json"))
        self.assertEqual(records[0]["id"], query)

    def test_recommend_authentication_phrases_without_alias_leak(self):
        for task in ("sign in", "sign-in", "log in"):
            with self.subTest(task=task):
                result = self.run_cli(SCRIPTS / "recommend.py", "--platform", "web", "--task", task, "--json")
                ids = {record["id"] for record in self.records(result)}
                self.assertTrue({"wcag-3.3.8", "wcag-3.3.9"}.issubset(ids))
        result = self.run_cli(SCRIPTS / "recommend.py", "--platform", "web", "--task", "access", "--json")
        self.assertTrue({"wcag-3.3.8", "wcag-3.3.9"}.isdisjoint(record["id"] for record in self.records(result)))

    def test_recommend_nonsense_tasks_are_empty(self):
        for task in ("with", "qzxv in plugh"):
            with self.subTest(task=task):
                result = self.run_cli(SCRIPTS / "recommend.py", "--platform", "web", "--task", task, "--json")
                self.assertEqual(self.records(result), [])

    def test_checkout_does_not_recommend_aesthetic_usability_effect(self):
        result = self.run_cli(SCRIPTS / "recommend.py", "--platform", "web", "--task", "checkout", "--json", "--limit", "100")
        self.assertNotIn("aesthetic-usability-effect", {record["id"] for record in self.records(result)})

    def test_keyboard_search_respects_watchos_and_physical_platforms(self):
        for platform in ("watchos", "physical"):
            with self.subTest(platform=platform):
                records = self.records(self.search("keyboard", "--platform", platform, "--json"))
                self.assertTrue(records)
                for record in records:
                    self.assertIn(platform, {name.lower() for name in record["platforms"]}, record["id"])

    def test_off_topic_tasks_have_no_recommendations(self):
        for task in ("fix bike", "sort recycling", "fold laundry", "water the plants", "buy groceries"):
            with self.subTest(task=task):
                result = self.run_cli(SCRIPTS / "recommend.py", "--platform", "web", "--task", task, "--json")
                self.assertEqual(self.records(result), [])

    def test_tui_navigation_recommends_multiple_principles(self):
        result = self.run_cli(SCRIPTS / "recommend.py", "--platform", "tui", "--task", "navigation", "--json")
        self.assertGreaterEqual(len({record["id"] for record in self.records(result)}), 3)

    def test_only_checklist_json_includes_unchecked_verification_items(self):
        args = ("--platform", "web", "--task", "checkout", "--json")
        records = self.records(self.run_cli(SCRIPTS / "checklist.py", *args))
        self.assertTrue(records)
        for record in records:
            with self.subTest(principle=record["id"]):
                self.assertTrue(record["checklist"])
                self.assertEqual(record["checklist"], ["[ ] " + item for item in record["verification"]])

        recommendations = self.records(self.run_cli(SCRIPTS / "recommend.py", *args))
        self.assertTrue(recommendations)
        for record in recommendations:
            self.assertNotIn("checklist", record)

    def test_recommendations_and_checklists_match_platform_and_task(self):
        for task in ("checkout", "checkout payment", "payment", "transaction"):
            with self.subTest(task=task):
                recommendations = self.records(
                    self.run_cli(
                        SCRIPTS / "recommend.py",
                        "--platform",
                        "web",
                        "--task",
                        task,
                        "--json",
                        "--limit",
                        "100",
                    )
                )
                self.assertTrue(recommendations)
                self.assertFalse(
                    any(record["id"] in {"wcag-2.4.3", "wcag-3.2.3"} for record in recommendations)
                )

        focus_order = self.records(self.search("focus order", "--json", "--limit", "100"))
        self.assertTrue(any(record["id"] == "wcag-2.4.3" for record in focus_order))
        self.assertTrue(any("focus order" in record["name"].lower() for record in focus_order))

        mobile_auth = self.records(
            self.run_cli(SCRIPTS / "checklist.py", "--platform", "mobile", "--task", "authentication", "--json", "--limit", "30")
        )
        self.assertTrue(mobile_auth)
        self.assertFalse(any(record["category"].startswith("wcag") for record in mobile_auth))
        self.assertTrue(any("recovery" in record["recommendation"].lower() for record in mobile_auth))

    def test_plain_web_text_spacing_has_actionable_guidance(self):
        result = self.search("Text Spacing", "--platform", "web")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("without changing other style properties", result.stdout.lower())
        self.assertIn("verify:", result.stdout.lower())
        self.assertIn("paragraph spacing", result.stdout.lower())

    def test_search_rejects_task_and_component_options(self):
        for option in ("--task", "--component"):
            with self.subTest(option=option):
                result = self.search("checkout", option, "form")
                self.assertEqual(result.returncode, 2)
                self.assertIn("unrecognized arguments", result.stderr)

    def test_framework_platform_and_wcag_scopes_do_not_leak(self):
        generic_web = self.records(self.search("material web", "--platform", "web", "--json", "--limit", "30"))
        self.assertFalse(any(record["category"] == "material-web" for record in generic_web))
        material_web = self.records(self.search("material web", "--platform", "web", "--framework", "material-web", "--json", "--limit", "30"))
        self.assertTrue(any(record["category"] == "material-web" for record in material_web))

        mobile = self.records(self.search("navigation", "--platform", "mobile", "--json", "--limit", "30"))
        self.assertFalse(any(record["category"] in {"apple-hig", "material-android"} for record in mobile))
        android = self.records(self.search("window size", "--platform", "android", "--json", "--limit", "30"))
        self.assertTrue(any(record["category"] == "material-android" for record in android))
        generic_compose = self.records(
            self.search("material-android-compose-interaction-feedback", "--platform", "android", "--json")
        )
        self.assertFalse(generic_compose)
        compose = self.records(
            self.search(
                "material-android-compose-interaction-feedback",
                "--platform",
                "android",
                "--framework",
                "compose",
                "--json",
            )
        )
        self.assertEqual(compose[0]["id"], "material-android-compose-interaction-feedback")
        ios = self.records(self.search("navigation", "--platform", "ios", "--json", "--limit", "30"))
        self.assertTrue(any(record["category"] == "apple-hig" for record in ios))
        self.assertFalse(any(record["category"] == "material-android" for record in ios))

        tui = self.records(self.search("keyboard", "--platform", "tui", "--json", "--limit", "30"))
        self.assertTrue(tui)
        self.assertTrue(all("tui" in {platform.lower() for platform in record["platforms"]} for record in tui))

        aa = self.records(self.search("wcag", "--platform", "web", "--level", "AA", "--json", "--limit", "30"))
        aaa = self.records(self.search("wcag", "--platform", "web", "--level", "AAA", "--json", "--limit", "30"))
        self.assertTrue(aa)
        self.assertFalse(any(record["category"].lower().endswith("-aaa") for record in aa))
        self.assertTrue(any(record["category"].lower().endswith("-aaa") for record in aaa))

    def test_meaningless_search_is_empty_and_blank_inputs_are_rejected(self):
        self.assertEqual(self.records(self.search("qzxv-plugh", "--json")), [])
        for command, args in (
            ("search.py", ("   ",)),
            ("recommend.py", ("--platform", "web", "--task", "   ")),
            ("recommend.py", ("--platform", "web", "--task", "checkout", "--component", "  ")),
        ):
            with self.subTest(command=command, args=args):
                result = self.run_cli(SCRIPTS / command, *args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("blank", result.stderr)

    def test_limit_must_be_positive_and_caps_output(self):
        for invalid in ("0", "-1"):
            result = self.search("keyboard", "--limit", invalid)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("positive integer", result.stderr)
        limited = self.records(self.search("keyboard", "--json", "--limit", "2"))
        self.assertEqual(len(limited), 2)
        one = self.records(self.search("keyboard", "--json", "--limit", "1"))
        self.assertEqual(len(one), 1)

    def test_coverage_counts_match_independent_registry_and_citation_count(self):
        principals = [
            record
            for path in sorted((ROOT / "data/principles").glob("*.json"))
            for record in json.loads(path.read_text(encoding="utf-8"))
        ]
        sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))["sources"]
        cited = {citation["source_id"] for record in principals for citation in record["sources"]}
        unused = sorted(source["id"] for source in sources if source["id"] not in cited)

        result = self.run_cli(SCRIPTS / "coverage.py", "--unused", "--json")
        report = self.records(result)
        self.assertEqual(report["sources"], {"registry": len(sources), "cited": len(cited), "unused": len(unused)})
        self.assertEqual(report["unused_ids"], unused)
        self.assertEqual(report["sources"]["registry"], report["sources"]["cited"] + report["sources"]["unused"])

    def copy_package(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        return shutil.copytree(
            ROOT, Path(temporary.name) / "package", ignore=shutil.ignore_patterns(".git", "__pycache__", "sources", "tests")
        )

    def validate_package(self, package):
        result = self.run_cli(package / "scripts/validate.py", "--json", cwd=package)
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        return result

    def test_validate_rejects_unsupported_keyword_in_unused_definition(self):
        package = self.copy_package()
        path = package / "data/principles.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        schema["$defs"]["unused_probe"] = {"bogusKeyword": True}
        path.write_text(json.dumps(schema), encoding="utf-8")

        result = self.validate_package(package)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertTrue(any("unused_probe" in error and "unsupported schema keyword" in error and "bogusKeyword" in error
                            for error in report["errors"]), report)

    def test_validate_reports_unknown_backticked_wcag_id(self):
        package = self.copy_package()
        with (package / "references/interaction.md").open("a", encoding="utf-8") as reference:
            reference.write("\n\n`wcag-9.9.9`\n")

        result = self.validate_package(package)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertTrue(any("principle ID 'wcag-9.9.9' is not in the corpus" in error for error in report["errors"]), report)

    def test_validate_ignores_links_in_markdown_code(self):
        for example in ("```\n[x](missing.md)\n```", "`[y](missing.md)`"):
            with self.subTest(example=example):
                package = self.copy_package()
                with (package / "rules/routing.md").open("a", encoding="utf-8") as routing:
                    routing.write(f"\n\n{example}\n\n[skill](skill://hci-design)\n")
                report = self.records(self.validate_package(package))
                self.assertEqual(report, {"ok": True, "errors": []})

                with (package / "rules/routing.md").open("a", encoding="utf-8") as routing:
                    routing.write("\n[broken](missing-outside-code.md)\n")
                result = self.validate_package(package)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertFalse(report["ok"])
                self.assertTrue(any("missing-outside-code.md" in error for error in report["errors"]), report)
                self.assertFalse(any("skill://" in error for error in report["errors"]), report)

    def test_validate_handles_schema_type_arrays_without_traceback(self):
        package = self.copy_package()
        path = package / "data/principles.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        schema["$defs"]["principle"]["properties"]["name"] = {"type": ["string", "null"]}
        path.write_text(json.dumps(schema), encoding="utf-8")

        result = self.validate_package(package)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

    def test_validate_accepts_integral_float_bounds_and_rejects_invalid_bounds(self):
        package = self.copy_package()
        path = package / "data/sources.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        for keyword, property_name in (("minItems", "sources"), ("minLength", "description")):
            original = schema["properties"][property_name]
            for value, valid in ((1.0, True), (-1, False), (True, False), (1.5, False)):
                with self.subTest(keyword=keyword, value=value):
                    schema["properties"][property_name] = {**original, keyword: value}
                    path.write_text(json.dumps(schema), encoding="utf-8")
                    result = self.validate_package(package)
                    report = json.loads(result.stdout)
                    if valid:
                        self.assertEqual(result.returncode, 0, report)
                        self.assertTrue(report["ok"], report)
                    else:
                        self.assertEqual(result.returncode, 1, report)
                        self.assertFalse(report["ok"], report)
                        self.assertIn(
                            f"data/sources.schema.json#/properties/{property_name}/{keyword}: expected a nonnegative integer",
                            report["errors"],
                        )
            schema["properties"][property_name] = original

    def test_validate_checks_type_and_required_array_shapes(self):
        package = self.copy_package()
        path = package / "data/sources.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        for rule, diagnostic in (
            ({"type": ["string", "string"]}, "/type: expected unique entries"),
            ({"required": ["name", "name"]}, "/required: expected unique entries"),
            ({"type": ["string", 1]}, ": unsupported schema type"),
            ({"type": []}, ": unsupported schema type"),
            ({"required": ["name", 1]}, "/required: expected an array of strings"),
            ({"required": "name"}, "/required: expected an array of strings"),
            ({"required": []}, None),
        ):
            with self.subTest(rule=rule):
                schema["properties"]["version"] = rule
                path.write_text(json.dumps(schema), encoding="utf-8")
                result = self.validate_package(package)
                report = json.loads(result.stdout)
                if diagnostic is None:
                    self.assertEqual(result.returncode, 0, report)
                    self.assertTrue(report["ok"], report)
                else:
                    self.assertEqual(result.returncode, 1, report)
                    self.assertFalse(report["ok"], report)
                    self.assertTrue(any(
                        f"data/sources.schema.json#/properties/version{diagnostic}" in error
                        for error in report["errors"]
                    ), report)

    def test_validate_checks_object_valued_additional_properties(self):
        package = self.copy_package()
        schema_path = package / "data/sources.schema.json"
        sources_path = package / "data/sources.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        sources = json.loads(sources_path.read_text(encoding="utf-8"))
        schema["additionalProperties"] = {"type": "string"}
        schema_path.write_text(json.dumps(schema), encoding="utf-8")
        sources["unexpected"] = "allowed"
        sources_path.write_text(json.dumps(sources), encoding="utf-8")
        result = self.validate_package(package)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])

        sources["unexpected"] = True
        sources_path.write_text(json.dumps(sources), encoding="utf-8")
        result = self.validate_package(package)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertEqual(report["errors"], ["data/sources.json.unexpected: expected string"])

    def test_validate_enum_distinguishes_boolean_from_integer(self):
        package = self.copy_package()
        schema_path = package / "data/sources.schema.json"
        sources_path = package / "data/sources.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        sources = json.loads(sources_path.read_text(encoding="utf-8"))
        schema["properties"]["version"] = {"enum": [1]}
        sources["version"] = True
        schema_path.write_text(json.dumps(schema), encoding="utf-8")
        sources_path.write_text(json.dumps(sources), encoding="utf-8")

        result = self.validate_package(package)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertTrue(any("must be one of" in error for error in report["errors"]), report)

    def test_validate_reports_malformed_nested_schema_as_json(self):
        package = self.copy_package()
        path = package / "data/sources.schema.json"
        schema = json.loads(path.read_text(encoding="utf-8"))
        for rule, diagnostic in (
            ({"enum": True}, "/enum: expected a nonempty array"),
            ({"$ref": "#/$defs/missing"}, "unresolved schema reference"),
            ({"$ref": "#/properties/version"}, "recursive schema reference"),
        ):
            with self.subTest(rule=rule):
                schema["properties"]["version"] = rule
                path.write_text(json.dumps(schema), encoding="utf-8")
                result = self.validate_package(package)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertFalse(report["ok"])
                self.assertTrue(any("data/sources.schema.json#/properties/version" in error and diagnostic in error
                                    for error in report["errors"]), report)

    def test_validate_ignores_wcag_ids_in_fenced_code(self):
        package = self.copy_package()
        with (package / "references/interaction.md").open("a", encoding="utf-8") as reference:
            reference.write("\n\n```\n`wcag-9.9.9`\n```\n")
        report = self.records(self.validate_package(package))
        self.assertEqual(report, {"ok": True, "errors": []})

    def test_validate_resolves_heading_with_inline_code_and_punctuation(self):
        package = self.copy_package()
        with (package / "references/research.md").open("a", encoding="utf-8") as reference:
            reference.write("\n\n## Use `search.py` here!\n\n[heading](#use-searchpy-here)\n")
        report = self.records(self.validate_package(package))
        self.assertEqual(report, {"ok": True, "errors": []})

    def test_validate_source_free_fixture_is_valid_before_mutations(self):
        with tempfile.TemporaryDirectory() as temporary:
            package = Path(temporary) / "package"
            shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns(".git", "__pycache__", "sources", "tests"))
            self.assertFalse((package / "sources").exists())
            result = subprocess.run(
                [PYTHON, str(package / "scripts/validate.py"), "--json"],
                cwd=package,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout), {"ok": True, "errors": []})

    def test_validate_reports_mutations_as_json_diagnostics(self):
        mutations = {
            "broken citation": ("principles", lambda records, sources: records[0]["sources"].__setitem__(0, {"source_id": "missing-source", "section": "section"})),
            "duplicate ID": ("principles", lambda records, sources: records.append(dict(records[0]))),
            "schema violation": ("principles", lambda records, sources: records[0].__setitem__("unexpected", "value")),
            "nonnormative MUST": ("principles", lambda records, sources: records[0].__setitem__("strength", "MUST")),
            "malformed source registry": ("sources", lambda records, sources: sources["sources"].__setitem__(0, None)),
            "null citation": ("principles", lambda records, sources: records[0]["sources"].__setitem__(0, None)),
            "empty citation source ID": ("principles", lambda records, sources: records[0]["sources"][0].__setitem__("source_id", [])),
            "boolean version": ("sources", lambda records, sources: sources.__setitem__("version", True)),
            "URI with whitespace": ("sources", lambda records, sources: sources["sources"][0].__setitem__("url", "https://example.org/bad uri")),
        }
        with tempfile.TemporaryDirectory() as temporary:
            package = Path(temporary) / "package"
            shutil.copytree(ROOT, package, ignore=shutil.ignore_patterns(".git", "__pycache__", "sources", "tests"))
            self.assertFalse((package / "sources").exists())
            principles_path = package / "data/principles/apple-hig.json"
            sources_path = package / "data/sources.json"
            pristine_principles = json.loads(principles_path.read_text(encoding="utf-8"))
            pristine_sources = json.loads(sources_path.read_text(encoding="utf-8"))

            for label, (target, mutate) in mutations.items():
                with self.subTest(label=label):
                    principles = json.loads(json.dumps(pristine_principles))
                    sources = json.loads(json.dumps(pristine_sources))
                    mutate(principles, sources)
                    principles_path.write_text(json.dumps(principles), encoding="utf-8")
                    sources_path.write_text(json.dumps(sources), encoding="utf-8")
                    result = subprocess.run(
                        [PYTHON, str(package / "scripts/validate.py"), "--json"],
                        cwd=package,
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    report = json.loads(result.stdout)
                    self.assertFalse(report["ok"])
                    self.assertTrue(report["errors"])
                    self.assertNotIn("Traceback", result.stdout + result.stderr)

            for label, empty in (("absent principle directory", False), ("empty principle directory", True)):
                with self.subTest(label=label):
                    shutil.rmtree(package / "data/principles")
                    if empty:
                        (package / "data/principles").mkdir()
                    sources_path.write_text(json.dumps(pristine_sources), encoding="utf-8")
                    result = subprocess.run(
                        [PYTHON, str(package / "scripts/validate.py"), "--json"],
                        cwd=package,
                        text=True,
                        capture_output=True,
                        check=False,
                    )
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    report = json.loads(result.stdout)
                    self.assertFalse(report["ok"])
                    self.assertTrue(report["errors"])
                    self.assertNotIn("Traceback", result.stdout + result.stderr)
                    if (package / "data/principles").exists():
                        shutil.rmtree(package / "data/principles")
                    shutil.copytree(ROOT / "data/principles", package / "data/principles")
            sources_path.write_text(json.dumps(pristine_sources), encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
