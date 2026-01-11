"""Tests for report generation module."""

import json
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from core.report_generator import ReportGenerator


class TestReportGenerator(unittest.TestCase):
    """Test cases for ReportGenerator."""

    def setUp(self):
        """Create temporary directory for test reports."""
        self.temp_dir = tempfile.mkdtemp()
        self.generator = ReportGenerator(output_dir=self.temp_dir)

    def test_generate_report(self):
        """Should generate complete report structure."""
        metrics_summary = {
            "duration_seconds": 300,
            "cpu": {"avg": 25.0, "max": 50.0, "min": 10.0},
            "memory": {"avg": 60.0, "max": 70.0, "min": 55.0}
        }
        activity_results = [
            {"activity": "send_email", "success": True, "duration_seconds": 5.0},
            {"activity": "url_navigation", "success": True, "duration_seconds": 3.0},
            {"activity": "web_search", "success": False, "duration_seconds": 2.0}
        ]

        report = self.generator.generate_report(metrics_summary, activity_results)

        self.assertIn("test_date", report)
        self.assertIn("test_name", report)
        self.assertIn("system_metrics_summary", report)
        self.assertIn("activities_performed", report)
        self.assertIn("activity_summary", report)

    def test_activity_summary(self):
        """Should correctly summarize activities."""
        activity_results = [
            {"activity": "send_email", "success": True, "duration_seconds": 5.0},
            {"activity": "send_email", "success": True, "duration_seconds": 4.0},
            {"activity": "url_navigation", "success": True, "duration_seconds": 3.0},
            {"activity": "url_navigation", "success": False, "duration_seconds": 1.0}
        ]

        report = self.generator.generate_report({}, activity_results)
        summary = report["activity_summary"]

        self.assertEqual(summary["total_activities"], 4)
        self.assertEqual(summary["by_type"]["send_email"]["count"], 2)
        self.assertEqual(summary["by_type"]["send_email"]["success"], 2)
        self.assertEqual(summary["by_type"]["url_navigation"]["success"], 1)
        self.assertEqual(summary["by_type"]["url_navigation"]["failed"], 1)

    def test_save_json_report(self):
        """Should save report as valid JSON file."""
        report = {
            "test_date": datetime.now().isoformat(),
            "test_name": "Test Report",
            "data": {"key": "value"}
        }

        filepath = self.generator.save_json_report(report, "test_report.json")

        self.assertTrue(filepath.exists())

        with open(filepath) as f:
            loaded = json.load(f)
            self.assertEqual(loaded["test_name"], "Test Report")

    def test_generate_email_body(self):
        """Should generate readable email body."""
        report = {
            "test_date": "2025-01-10T12:00:00",
            "system_metrics_summary": {
                "duration_seconds": 300,
                "cpu": {"avg": 25.0, "max": 50.0, "min": 10.0},
                "memory": {"avg": 60.0, "max": 70.0},
                "disk_io": {"total_read_mb": 100, "total_write_mb": 50},
                "network_io": {"total_sent_mb": 10, "total_recv_mb": 20}
            },
            "activities_performed": [
                {"activity": "send_email", "success": True, "duration_seconds": 5.0, "recipient": "test@test.com"},
                {"activity": "url_navigation", "success": True, "duration_seconds": 3.0, "url": "https://google.com"}
            ],
            "activity_summary": {
                "total_activities": 2,
                "total_duration_seconds": 8.0,
                "by_type": {
                    "send_email": {"count": 1, "success": 1, "failed": 0},
                    "url_navigation": {"count": 1, "success": 1, "failed": 0}
                }
            }
        }

        body = self.generator.generate_email_body(report)

        # Check key sections are present
        self.assertIn("CrowdStrike Performance Test Report", body)
        self.assertIn("SYSTEM METRICS SUMMARY", body)
        self.assertIn("ACTIVITIES PERFORMED", body)
        self.assertIn("DETAILED ACTIVITY LOG", body)
        self.assertIn("CPU:", body)
        self.assertIn("Memory:", body)

    def test_generate_email_body_empty_metrics(self):
        """Should handle empty metrics gracefully."""
        report = {
            "test_date": "2025-01-10T12:00:00",
            "system_metrics_summary": {},
            "activities_performed": [],
            "activity_summary": {"total_activities": 0, "by_type": {}, "total_duration_seconds": 0}
        }

        body = self.generator.generate_email_body(report)

        self.assertIn("CrowdStrike Performance Test Report", body)
        self.assertIn("Total Activities: 0", body)


if __name__ == '__main__':
    unittest.main()
