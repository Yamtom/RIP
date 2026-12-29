"""Offline regression checks for resumable reviews and opt-in source edits."""
from contextlib import closing, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import rip_code_review as code, rip_local_review as review


class LocalReview(unittest.TestCase):
    def test_chunk_resume(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            args = (review.profiles("test", 8192), "digest", "test", 8192, 5, "events/sample.txt")
            with closing(review.open_checkpoints(directory)) as db:
                with patch.object(review, "review", return_value=[]):
                    review.saved_review(db, *args, 1, ["a", "b"])
                with patch.object(review, "indexed_review", side_effect=ConnectionRefusedError):
                    self.assertTrue(review.saved_review(db, *args, 1, ["a", "b"], True)[1])
                    with self.assertRaises(ConnectionRefusedError):
                        review.saved_review(db, *args, 2, ["b", "c"], True)
                self.assertEqual(db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0], 1)
            with closing(review.open_checkpoints(directory)) as db:
                with patch.object(review, "indexed_review", return_value=[{"line": 4}]) as model:
                    review.saved_review(db, *args, 2, ["b", "c"], True, (3, ["c", "d"]))
                    self.assertEqual(model.call_args.args[-1], ["b", "c", "d"])
                    self.assertEqual(review.saved_review(db, *args, 3, ["c", "d"], True), ([{"line": 4}], True))
                    self.assertEqual(model.call_count, 1)
                    review.saved_review(db, args[0], "modified", *args[2:], 3, ["c", "d"], True)
                    self.assertEqual(model.call_count, 2)

    def test_indexed_evidence(self):
        item = dict(line=2, reason="example\n### injected", suggestion="check", kind="logic")
        def result(*_):
            return {"done": True, "message": {"content": json.dumps({"findings": [item]})}}
        args = ("test", 8192, 5, "example.txt", 1, ["# test", "\tlimit = { }"])
        with patch.object(review, "request", side_effect=result):
            finding, = review.indexed_review(*args)
            self.assertEqual(finding["evidence"], "limit = { }")
            self.assertNotIn("\n", finding["reason"])
            for invalid in (1, 3, True, "2"):
                item["line"] = invalid
                with self.assertRaises(ValueError):
                    review.indexed_review(*args)

    def test_no_partial_write(self):
        source = "\tOR = {\n\t\tOR = { alliance_with = POL alliance_with = PLC }\n\t\tguard = yes\n\t}\n"
        path = "missions/test.txt"
        for guard in ("", "guard = {\n\tOR = {\n\t\talliance_with = POL\n\t\tAND = {\n\t\t\talliance_with = PLC\n\t\t}\n\t}\n}\n"):
            self.assertEqual(code.propose(path, source, code.pact_guards(guard)), [])
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as output:
            root = Path(tmp).resolve()
            definitions = root / "common/scripted_triggers/zaz_het_triggers.txt"
            manifest = root / "tools/data/vanilla_overrides_manifest.json"
            file = root / path
            for target in (definitions, manifest, file):
                target.parent.mkdir(parents=True, exist_ok=True)
            definitions.write_text("guard = {\n\tOR = {\n\t\talliance_with = POL\n\t\talliance_with = PLC\n\t}\n}\n",
                                   encoding="utf-8")
            manifest.write_text('{"overrides": []}', encoding="utf-8")
            initial = source.replace("\n", "\r\n").encode()
            file.write_bytes(initial)
            with closing(review.open_checkpoints(root)) as db:
                args = (root, root, db, [file])
                code.run(*args, None)
                self.assertEqual(file.read_bytes(), initial)
                token = output.getvalue().splitlines()[1].split()[0]
                with self.assertRaises(ValueError):
                    code.run(*args, [token, "bogus"])
                self.assertEqual(file.read_bytes(), initial)
                file.write_bytes(initial + b"# edited\r\n")
                with self.assertRaises(ValueError):
                    code.run(*args, [token])
                file.write_bytes(initial)
                code.run(*args, [token])
                self.assertEqual(file.read_bytes(), b"\tguard = yes\r\n")
                with self.assertRaises(ValueError):
                    code.run(*args, [token])

    def test_or_rewrites(self):
        path = "common/scripted_triggers/example.txt"
        trigger = "\tOR = {\n\t\thas_reform = first\n\t}\n"
        self.assertEqual(code.rewrite(trigger, code.propose(path, trigger, {})), "\thas_reform = first\n")
        self.assertEqual(code.propose(path, trigger.replace("OR", "NOT"), {}), [])
        self.assertEqual(code.propose(path, trigger.replace("has_reform", "add_prestige"), {}), [])
        self.assertEqual(code.propose(path, 'description = "\n' + trigger + '"\n', {}), [])
        nested = "\tOR = {\n\t\tOR = { has_reform = first has_reform = second }\n\t}\n"
        self.assertEqual(code.rewrite(nested, code.propose(path, nested, {})),
                         "\tOR = {\n\t\thas_reform = first\n\t\thas_reform = second\n\t}\n")

    def test_filter_requires_exact_scopes_and_evidence(self):
        body = "is_city = yes controlled_by = owner religion = orthodox has_missionary = no"
        text = (f"  allow = {{ any_owned_province = {{ {body} }} }}\n"
                "  effect = {\n   add_adm_power = -100 add_dip_power = -50\n"
                f"   random_owned_province = {{\n    limit = {{ {body} }}\n   }}\n  }}")
        helpers = {body: "rip_eligible"}
        edits = code.shared_filters(text, {1}, helpers)
        self.assertEqual(code.rewrite(text, edits), text.replace(body, "rip_eligible = yes"))
        self.assertEqual(code.shared_filters(text, set(), helpers), [])
        self.assertEqual(code.shared_filters(text, {1}, {}), [])
        self.assertEqual(code.shared_filters(text.replace("orthodox", "catholic", 1), {1}, helpers), [])
        self.assertEqual(code.shared_filters(text.replace("random_owned", "random_neighbor"), {1}, helpers), [])

    def test_event_filters_keep_counts_and_ownership(self):
        body = "\t\tOR = { area = example_area province_id = 1 }\n\t\tcontrolled_by = ROOT\n\t\tis_core = ROOT\n"
        helpers = {" ".join(body.split()): "valid_seat"}
        effect = "\tevery_owned_province = {\n\t\tlimit = {\n" + body + "\t\t}\n\t}\n"
        text = effect + "\tnum_of_owned_provinces_with = {\n\t\tvalue = 2\n" + body + "\t}\n"
        edits = code.event_filters(text, {3}, helpers)
        self.assertEqual(code.rewrite(text, edits), text.replace(body, "\t\tvalid_seat = yes\n"))
        self.assertEqual(code.event_filters(text, {1}, helpers), [])
        self.assertEqual(code.event_filters(text.replace("is_core = ROOT", "is_core = FROM", 1), {3}, helpers), [])


if __name__ == "__main__":
    unittest.main()
