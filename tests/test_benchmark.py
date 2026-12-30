import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "benchmarks" / "benchmark.py"


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(directory.cleanup)
        self.companion = Path(directory.name)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(BENCHMARK), *args],
            cwd=self.companion,
            capture_output=True,
        )

    def report(self, *args):
        result = self.run_cli(*args, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def write_skill(self, description, disabled="false # visible"):
        (self.companion / "SKILL.md").write_text(
            "---\nname: antislop # companion\n"
            f"description: {description}\n"
            f"disable-model-invocation: {disabled}\n---\n",
            encoding="utf-8",
        )

    def test_metadata_counts_decoded_utf8_without_trailing_comments(self):
        for description, expected in (
            ("'>'", 12),
            ("'>' # literal", 12),
            ('">" # literal', 12),
            ('"a # b" # outside', 16),
            (r'"say \"hi\"" # outside', 19),
            ("'don''t' # outside", 16),
            ("C# # comment", 13),
            ("café", 16),
        ):
            with self.subTest(description=description):
                self.write_skill(description)
                report = self.report("--profile", "antislop", "--antislop", self.companion)
                self.assertEqual(report["visible_metadata_bytes"]["antislop"], expected)

    def test_commented_disable_flag_hides_metadata_but_not_file(self):
        self.write_skill("Hidden", "true # manual only")
        report = self.report("--profile", "antislop", "--antislop", self.companion)
        self.assertNotIn("antislop", report["visible_metadata_bytes"])
        self.assertIn("antislop", report["companion_bytes"])

    def test_malformed_quotes_and_block_scalars_identify_field_and_file(self):
        for description, error in (
            ("'open", "invalid quoted"),
            ('"open', "invalid quoted"),
            ("'closed' junk", "invalid quoted"),
            (r'"bad\q"', "invalid double-quoted"),
            *((marker, "unsupported YAML block scalar for") for marker in (
                "|", ">", "|-", ">-", "|+", ">+", "|2-", ">+2 # folded",
            )),
        ):
            with self.subTest(description=description):
                self.write_skill(description)
                result = self.run_cli("--profile", "antislop", "--antislop", self.companion, "--json")
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b"")
                self.assertIn(f"{error} description: {self.companion / 'SKILL.md'}", result.stderr.decode())

    def test_backend_selects_nothing_while_checkout_selects_router_and_specialists(self):
        backend = self.report("--case", "backend")
        checkout = self.report("--case", "checkout")
        self.assertEqual(backend["selected_hci"], {})
        self.assertEqual(backend["selected_hci_bytes"], 0)
        self.assertEqual(backend["visible_metadata_bytes"], checkout["visible_metadata_bytes"])
        self.assertEqual(set(checkout["selected_hci"]), {
            "hci-design", "hci-interaction", "hci-accessibility", "hci-task-analysis",
        })
        self.assertGreater(checkout["selected_hci_bytes"], 0)

    def test_prompt_only_emits_exact_prompt_without_skills_or_rubric(self):
        cases = json.loads(BENCHMARK.with_name("cases.json").read_text(encoding="utf-8"))
        result = self.run_cli("--case", "micro", "--profile", "combined", "--root", ".", "--prompt-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, cases["micro"]["prompt"].encode("utf-8"))
        self.assertEqual(result.stderr, b"")


if __name__ == "__main__":
    unittest.main()
