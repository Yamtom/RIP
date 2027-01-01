"""Offline checks for tools/finish_ai_text_audit.py: queue, resume and report maths."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import finish_ai_text_audit as audit  # noqa: E402
from audit_eu4_loc import Entry  # noqa: E402


def words(n: int, tag: str) -> str:
    return " ".join(f"{tag}{i}" for i in range(n))


class AiTextAudit(unittest.TestCase):
    def test_units(self):
        entries = [
            Entry("english", "title", "a.yml", 2, "Short title"),
            Entry("english", "long", "a.yml", 3, words(60, "l")),
            Entry("english", "one", "a.yml", 4, words(40, "o")),
            Entry("english", "copy", "a.yml", 5, words(40, "o")),
            Entry("english", "two", "a.yml", 6, words(40, "t")),
            Entry("english", "rest", "b.yml", 2, words(20, "r")),
        ]
        units = {u.kind: u for u in audit.loc_units(entries, "rip", {"a.yml"})}
        self.assertEqual(units["entry"].keys, ("long",))
        self.assertEqual(units["chunk"].keys, ("one", "two"))
        self.assertEqual((units["chunk"].line, units["chunk"].owner), (4, "генератор"))

    def test_resume_skips_scored_text_and_broken_tail(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.jsonl"
            unit = audit.Unit("english", "entry", "rip", "a.yml", 1, ("k",), "text")
            with path.open("w", encoding="utf-8") as handle:
                audit.save(handle, unit.id, 0.91234567)
                handle.write('{"id": "cut')
            self.assertEqual(audit.load_scores(path), {unit.id: 0.91235})
            changed = audit.Unit("english", "entry", "rip", "a.yml", 1, ("k",), "text edited")
            self.assertNotIn(changed.id, audit.load_scores(path))
            with patch.object(audit, "SCORES", path), \
                    patch.object(audit, "wait_for_gpu", side_effect=AssertionError("must not need the GPU")):
                self.assertTrue(audit.score_all([unit], None))
                self.assertFalse(audit.score_all([unit, changed], audit.monotonic()))

    def test_docs(self):
        text = "\n".join(["> " + words(30, "а"), ">", "> " + words(40, "б"), "```", words(50, "код"), "```",
                          "| таблиця | рядок |", "- " + words(100, "в"), "", words(80, "sha")])
        rows = list(audit.doc_rows(text))
        self.assertEqual([(line, len(row.split())) for line, _, row in rows], [(1, 30), (3, 40), (8, 90), (8, 10)])
        self.assertEqual([len(part) for part in audit.chunks(rows, 60, 110)], [2, 2])
        self.assertEqual([len(p) for p in audit.chunks([(1, "", words(50, "a")), (2, "", words(90, "b"))], 60, 110)], [2])

    def test_numbers_only_variants_count_once(self):
        entries = [Entry("english", f"k{n}", "a.yml", n, f"Capacity {n} of 100. " + words(55, "w")) for n in range(1, 5)]
        self.assertEqual(len(list(audit.loc_units(entries, "rip"))), 1)

    def test_batches_keep_every_unit(self):
        units = [audit.Unit("english", "entry", "rip", "a.yml", n, ("k",), "x" * n) for n in (10, 9000, 300, 301)]
        found = [u for batch in audit.batches(units, {u.id: u.line for u in units}) for u in batch]
        self.assertEqual([u.line for u in found], [9000, 301, 300, 10])

    def test_statistics(self):
        self.assertEqual(audit.separation([1.0, 1.1], [0.8, 0.9]), 1.0)
        self.assertEqual(audit.separation([1.0, 1.1], [1.0, 1.1]), 0.5)
        low, high = audit.null_range(0.05, 400, 500)
        self.assertTrue(0.01 < low < 0.05 < high < 0.09)
        self.assertEqual(audit.quantile(range(101), 0.05), 5)
        self.assertGreater(audit.repeat_share("fund the node now " * 6), 0.5)
        self.assertEqual(audit.repeat_share(words(30, "w")), 0.0)


if __name__ == "__main__":
    unittest.main()
