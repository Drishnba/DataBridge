import unittest
from databridge.app import Application

class DataBridgeRegressionTests(unittest.TestCase):
    def setUp(self): self.app = Application()

    def test_bad_rows_are_reported_with_line_numbers(self):
        result = self.app.runner.run("J1", "station-a", ["A,10", "broken", "B,-2", "C,x"])
        self.assertEqual(result.status, "PARTIAL")
        self.assertEqual([e["line"] for e in result.errors], [2, 3, 4])
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 1, "total": 10})

    def test_success_only_when_all_rows_valid(self):
        result = self.app.runner.run("J1", "station-a", ["A,10", "bad-row"])
        self.assertNotEqual(result.status, "SUCCESS")

    def test_identical_duplicate_does_not_increase_count(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        result = self.app.runner.run("J2", "station-a", ["A,10"])
        self.assertEqual(result.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 1, "total": 10})

    def test_changed_duplicate_is_reported_as_conflict(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        result = self.app.runner.run("J2", "station-a", ["A,11"])
        self.assertEqual(result.status, "PARTIAL")
        self.assertIn("conflict", result.errors[0]["reason"])
        self.assertEqual(self.app.analytics.summary("station-a")["total"], 10)

    def test_partial_job_can_be_retried_with_same_id(self):
        first = self.app.runner.run("J1", "station-a", ["A,10", "bad"])
        second = self.app.runner.run("J1", "station-a", ["A,10", "B,20"])
        self.assertEqual(first.status, "PARTIAL")
        self.assertEqual(second.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 2, "total": 30})

    def test_completed_job_is_skipped(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        result = self.app.runner.run("J1", "station-a", ["B,20"])
        self.assertEqual(result.status, "SKIPPED")
        self.assertEqual(self.app.analytics.summary("station-a")["count"], 1)

    def test_key_is_source_and_external_id(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        self.app.runner.run("J2", "station-b", ["A,20"])
        self.assertEqual(self.app.analytics.summary("station-a")["total"], 10)
        self.assertEqual(self.app.analytics.summary("station-b")["total"], 20)

    def test_empty_id_and_extra_columns_are_rejected(self):
        result = self.app.runner.run("J1", "station-a", [",10", "A,10,extra"])
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(len(result.errors), 2)

if __name__ == "__main__": unittest.main()
