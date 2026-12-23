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
