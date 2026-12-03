import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TriageTest(unittest.TestCase):
    def triage(self, name, output):
        return subprocess.run(
            [sys.executable, "triage.py", f"examples/{name}.json", str(output)],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_deduplicated_queue_and_resolvable_evidence(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            output = Path(folder) / "queue.csv"
            result = self.triage("policy_summary", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("2 topic groups", result.stdout)
            self.assertIn("3/4 unique ads affected", result.stdout)
            with output.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 3)
            self.assertEqual({row["ad_id"] for row in rows}, {"ad-101", "ad-102", "ad-103"})
            source = json.loads((ROOT / "examples/policy_summary.json").read_text())
            for row in rows:
                pointer = row["evidence_pointer"]
                index = int(pointer.split("/")[1])
                self.assertEqual(source[index]["ad_id"], row["ad_id"])
                value = source
                for token in pointer[1:].split("/"):
                    value = value[int(token)] if isinstance(value, list) else value[token]
                self.assertTrue(value)
            self.assertTrue(rows[0]["evidence_pointer"].startswith("/3/"))

    def test_missing_evidence(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            output = Path(folder) / "queue.csv"
            result = self.triage("policy_summary_invalid", output)
            self.assertEqual(result.returncode, 1)
            self.assertIn("MISSING_EVIDENCE /0/policy_summary/policy_topic_entries/0/evidences", result.stderr)
            self.assertFalse(output.exists())
