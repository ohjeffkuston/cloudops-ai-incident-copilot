import unittest

from cloudops_copilot.triage import render_incident_markdown, triage_alert


class TriageTests(unittest.TestCase):
    def test_production_latency_is_sev_one(self):
        alert = {
            "service": "checkout-api",
            "environment": "production",
            "metric": "p95_latency_ms",
            "observed_value": 2200,
            "threshold": 1000,
            "source": "cloudwatch",
        }
        result = triage_alert(alert)
        self.assertEqual(result.severity, "SEV-1")
        self.assertEqual(result.matched_runbook, "High latency / saturation")
        self.assertIn("checkout-api", render_incident_markdown(alert, result))

    def test_missing_required_field_is_rejected(self):
        with self.assertRaises(ValueError):
            triage_alert({"service": "api"})


if __name__ == "__main__":
    unittest.main()

