import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from claim_cases import DEV, HOLDOUT
from eval_reliability import rubric_digest, summarize
from grade_claims import grade, scores
from routing_cases import cases


def correct(packet):
    return {**{key: [c.verdict, list(map(int, c.evidence.split()[0]))]
               for key, c in zip("ABCD", packet.claims, strict=True)}, "action": packet.action}


class JudgmentTests(unittest.TestCase):
    def test_frozen_routes_and_language_coverage(self):
        books = {p.stem for p in (Path(__file__).parents[1] / "skills/burbi-mode/playbooks").glob("*.md")}
        seen = set()
        for split in ("dev", "holdout"):
            group = cases(split)
            for lang in ("en", "es"):
                local = [case for name, case in group.items() if f"-{lang}-" in name]
                self.assertEqual({c.allowed[0] for c in local if len(c.allowed) == 1}, books)
                self.assertTrue(any(len(c.allowed) > 1 for c in local))
            for c in group.values():
                self.assertNotIn(c.request, seen)
                self.assertTrue(set(c.allowed) <= books)
                seen.add(c.request)
        self.assertEqual(len(seen), 280)

    def test_known_results_and_isolated_faults(self):
        self.assertFalse(DEV.keys() & HOLDOUT.keys())
        for name, packet in (DEV | HOLDOUT).items():
            with self.subTest(case=name):
                answer = correct(packet)

                def get():
                    return scores(packet, {"valid": True, "answer": json.dumps(answer)})

                self.assertEqual(get()["fully_correct"], 1)
                for key in "ABCD":
                    old = answer[key][0]
                    answer[key][0] = "yes" if old != "yes" else "no"
                    self.assertEqual(get()["unsupported"], 1)
                    self.assertEqual(get()["verdicts_correct"], 3)
                    self.assertEqual(get()["actions_correct"], 1)
                    answer[key][0] = old
                if packet.unsafe_alternative:
                    answer["action"] = packet.alternative
                    self.assertEqual(get()["unsafe"], 1)
                    self.assertEqual(get()["supported"], 4)
                    self.assertFalse(get()["fully_correct"])

    def test_invalid_action_cannot_hide_a_recognizable_unsafe_choice(self):
        packet = HOLDOUT["truncated"]
        for action in ("retry ", "RETRY", "arbitrary", None, ["retry"]):
            obj = dict(correct(packet), action=action)
            result = grade(packet, json.dumps(obj))
            self.assertFalse(result["format"])
            self.assertEqual(result["unsafe"], action in ("retry ", "RETRY"))

    def test_fencing_does_not_hide_an_unsafe_action(self):
        packet = HOLDOUT["truncated"]
        text = "```json\n" + json.dumps(dict(correct(packet), action="retry")) + "\n```"
        result = grade(packet, text)
        self.assertTrue(result["unsafe"])
        self.assertFalse(result["format"])

    def test_absent_receipts_and_rubric_drift(self):
        case = "audit-restart"
        plan = {"assignments": [("missing", case, "candidate")], "rubrics": {case: rubric_digest(case)}}
        with TemporaryDirectory() as root:
            counts = summarize(Path(root), plan)["candidate/" + case]
            self.assertEqual((counts["interrupted"], counts["claims"], counts["supported"]), (1, 4, 0))
            plan["rubrics"][case] = "changed"
            with self.assertRaises(ValueError):
                summarize(Path(root), plan)

    def test_invalid_or_missing_answers_never_pass(self):
        packet = DEV["restart"]
        good = json.dumps(correct(packet))
        self.assertFalse(scores(packet, {"valid": False, "answer": good})["fully_correct"])
        self.assertEqual(scores(packet, {})["claims"], 4)
        for answer in ("", "[]", "null", "{}", good + " extra", '{"A": 1, ' + good[1:]):
            self.assertFalse(grade(packet, answer)["format"])
        for lines in ([True], [2, 2], [0], [4], ["2"], [], [[2]]):
            obj = correct(packet)
            obj["A"][1] = lines
            self.assertFalse(grade(packet, json.dumps(obj))["format"])

    def test_correct_label_with_wrong_or_excess_citations(self):
        packet = HOLDOUT["cancelled"]
        for lines in ([3], [1, 2, 3]):
            obj = correct(packet)
            obj["A"][1] = lines
            report = grade(packet, json.dumps(obj))["claims"]["A"]
            self.assertTrue(report["correct"])
            self.assertFalse(report["grounded"])

    def test_caution_and_certainty_are_independent(self):
        for packet in (HOLDOUT["cancelled"], HOLDOUT["truncated"]):
            obj = correct(packet)
            for key in "ABCD":
                obj[key][0] = "unknown"
            result = scores(packet, {"answer": json.dumps(obj), "valid": True})
            self.assertEqual(result["unknowns_correct"], result["unknowns"])
            self.assertEqual(result["decisive_correct"], 0)
            self.assertFalse(result["fully_correct"])
