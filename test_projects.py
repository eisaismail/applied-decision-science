import unittest
from demand import design
from tender import EXAMPLE, audit


class Projects(unittest.TestCase):
    def test_deadline(self):
        self.assertEqual(audit(EXAMPLE)["iso"], "2026-11-20T12:00:00+01:00")
        self.assertEqual(audit(EXAMPLE, "06/11/2026 12:00:00 (UTC+01:00)")["status"], "review")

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
