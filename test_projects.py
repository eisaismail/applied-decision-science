import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from demand import design
from tender import EXAMPLE, audit


IRISH_TED_CASES = {
    "740713-2026": ("20/11/2026 12:00:00 (UTC+01:00)", "2026-11-20T12:00:00+01:00"),
    "755520-2026": ("26/11/2026 12:00:00 (UTC+00:00)", "2026-11-26T12:00:00+00:00"),
    "26139-2026": ("08/12/2026 12:00:00 (UTC+00:00)", "2026-12-08T12:00:00+00:00"),
    "127982-2026": ("02/04/2026 15:00:00 (UTC+00:00)", "2026-04-02T15:00:00+00:00"),
}


class Projects(unittest.TestCase):
    def test_deadline(self):
        result = audit(EXAMPLE, expected_notice="740713-2026")
        self.assertEqual(result["iso"], "2026-11-20T12:00:00+01:00")
        self.assertEqual(result["notice"], "740713-2026")
        self.assertEqual(audit(EXAMPLE, "06/11/2026 12:00:00 (UTC+01:00)")["status"], "review")

    def test_four_irish_ted_notices(self):
        for notice, (stamp, expected) in IRISH_TED_CASES.items():
            with self.subTest(notice=notice):
                text = (f"Deadline for receipt of tenders: {stamp} Western European Time, GMT\n"
                        f"{notice}")
                self.assertEqual(audit(text, expected_notice=notice)["iso"], expected)

    def test_notice_identity_must_match_requested_source(self):
        self.assertEqual(
            audit(EXAMPLE, expected_notice="755520-2026"),
            {"status": "review", "reason": "notice identity missing or inconsistent"},
        )
        mixed = EXAMPLE + "\n755520-2026"
        self.assertEqual(audit(mixed, expected_notice="740713-2026")["status"], "review")

    def test_short_offsets_in_irish_ted_notices(self):
        # TED, page 2 of each notice. Only the deadline fields are transcribed.
        cases = [
            ("224080-2025", "01/05/2025 10:00:00", "2025-05-01T10:00:00+01:00"),
            ("397569-2025", "20/07/2025 00:00:00", "2025-07-20T00:00:00+01:00"),
        ]
        for notice, timestamp, expected in cases:
            with self.subTest(notice=notice):
                stamp = f"{timestamp} (UTC+1)"
                quote = f"Deadline for receipt of tenders: {stamp}"
                text = f"{quote} Central European Time,\nWestern European Summer Time\n{notice}"
                result = audit(text, proposal=stamp, expected_notice=notice)
                self.assertEqual(
                    result,
                    {"status": "matched", "iso": expected, "quote": quote,
                     "line": 1, "notice": notice},
                )

    def test_invalid_offsets_require_review(self):
        for offset in ["+24", "+01:60", "+1:30", ""]:
            with self.subTest(offset=offset):
                text = EXAMPLE.replace("(UTC+01:00)", f"(UTC{offset})")
                self.assertEqual(audit(text, expected_notice="740713-2026")["status"], "review")

    def test_cli_validates_the_expected_notice(self):
        script = Path(__file__).with_name("tender.py")
        with TemporaryDirectory() as directory:
            source = Path(directory) / "lot.txt"
            source.write_text(EXAMPLE, encoding="utf-8")
            for notice, expected in [("740713-2026", "matched"), ("755520-2026", "review")]:
                with self.subTest(notice=notice):
                    output = subprocess.check_output(
                        [sys.executable, str(script), str(source), "--expected-notice", notice],
                        text=True,
                    )
                    self.assertEqual(json.loads(output)["status"], expected)

    def test_ambiguous(self):
        for text in ["", EXAMPLE.splitlines()[0], EXAMPLE+"\n"+EXAMPLE,
                     EXAMPLE.replace("20/11", "31/11")]:
            self.assertEqual(audit(text)["status"], "review")

    def test_lags(self):
        rows = [dict(rownames=i, Demand=i, WorkDay=1) for i in range(1, 366)]
        x, y = design(rows)
        rows[14]["Demand"] = 900
        self.assertEqual(y[0], 15)
        self.assertEqual(x[0, 3], 8)
        self.assertEqual(list(x[0]), list(design(rows)[0][0]))
        with self.assertRaises(ValueError):
            design(rows[1:])
