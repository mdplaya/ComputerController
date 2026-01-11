"""Report generation module for test results."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any


class ReportGenerator:
    """Generates test reports in various formats.

    Creates JSON reports for machine processing and plain text
    reports suitable for email summaries.
    """

    def __init__(self, output_dir: str = "reports"):
        """Initialize report generator.

        Args:
            output_dir: Directory to save generated reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def generate_report(
        self,
        metrics_summary: Dict,
        activity_results: List[Dict],
        test_date: datetime = None
    ) -> Dict:
        """Generate complete test report.

        Args:
            metrics_summary: Summary statistics from MetricsCollector
            activity_results: List of activity result dictionaries
            test_date: Date/time of test (defaults to now)

        Returns:
            Complete report dictionary
        """
        test_date = test_date or datetime.now()

        report = {
            "test_date": test_date.isoformat(),
            "test_name": f"CrowdStrike Performance Test - {test_date.strftime('%Y-%m-%d')}",
            "system_metrics_summary": metrics_summary,
            "activities_performed": activity_results,
            "activity_summary": self._summarize_activities(activity_results)
        }

        return report

    def _summarize_activities(self, activities: List[Dict]) -> Dict:
        """Create summary of all activities.

        Args:
            activities: List of activity result dictionaries

        Returns:
            Summary dictionary with counts and statistics
        """
        summary: Dict[str, Any] = {
            "total_activities": len(activities),
            "by_type": {},
            "total_duration_seconds": 0.0
        }

        for activity in activities:
            activity_type = activity.get("activity", "unknown")
            if activity_type not in summary["by_type"]:
                summary["by_type"][activity_type] = {
                    "count": 0,
                    "success": 0,
                    "failed": 0
                }

            summary["by_type"][activity_type]["count"] += 1
            if activity.get("success", False):
                summary["by_type"][activity_type]["success"] += 1
            else:
                summary["by_type"][activity_type]["failed"] += 1

            summary["total_duration_seconds"] += activity.get("duration_seconds", 0)

        return summary

    def save_json_report(self, report: Dict, filename: str = None) -> Path:
        """Save report as JSON file.

        Args:
            report: Report dictionary to save
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to saved file
        """
        if filename is None:
            filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        filepath = self.output_dir / filename

        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        return filepath

    def generate_email_body(self, report: Dict) -> str:
        """Generate plain text email body from report.

        Args:
            report: Report dictionary

        Returns:
            Formatted plain text suitable for email
        """
        lines = [
            "CrowdStrike Performance Test Report",
            f"Test Date: {report.get('test_date', 'N/A')}",
            "",
            "=== SYSTEM METRICS SUMMARY ===",
        ]

        metrics = report.get("system_metrics_summary", {})
        if metrics:
            duration = metrics.get('duration_seconds')
            if duration:
                lines.append(f"Test Duration: {duration:.1f} seconds")

            cpu = metrics.get("cpu", {})
            if cpu:
                lines.append(
                    f"CPU: Avg {cpu.get('avg', 0):.1f}%, "
                    f"Max {cpu.get('max', 0):.1f}%, "
                    f"Min {cpu.get('min', 0):.1f}%"
                )

            mem = metrics.get("memory", {})
            if mem:
                lines.append(
                    f"Memory: Avg {mem.get('avg', 0):.1f}%, "
                    f"Max {mem.get('max', 0):.1f}%"
                )

            disk = metrics.get("disk_io", {})
            if disk:
                lines.append(
                    f"Disk I/O: Read {disk.get('total_read_mb', 0):.2f} MB, "
                    f"Write {disk.get('total_write_mb', 0):.2f} MB"
                )

            net = metrics.get("network_io", {})
            if net:
                lines.append(
                    f"Network I/O: Sent {net.get('total_sent_mb', 0):.2f} MB, "
                    f"Recv {net.get('total_recv_mb', 0):.2f} MB"
                )

        lines.extend([
            "",
            "=== ACTIVITIES PERFORMED ===",
        ])

        summary = report.get("activity_summary", {})
        lines.append(f"Total Activities: {summary.get('total_activities', 0)}")
        lines.append(
            f"Total Activity Duration: "
            f"{summary.get('total_duration_seconds', 0):.1f} seconds"
        )

        for activity_type, stats in summary.get("by_type", {}).items():
            lines.append(
                f"  - {activity_type}: "
                f"{stats['success']}/{stats['count']} successful"
            )

        lines.extend([
            "",
            "=== DETAILED ACTIVITY LOG ===",
        ])

        for i, activity in enumerate(report.get("activities_performed", []), 1):
            activity_type = activity.get("activity", "unknown")
            duration = activity.get("duration_seconds", 0)
            success = "SUCCESS" if activity.get("success") else "FAILED"

            # Get relevant detail
            detail = (
                activity.get("url") or
                activity.get("query") or
                activity.get("recipient") or
                ""
            )

            lines.append(f"{i}. [{success}] {activity_type} ({duration:.2f}s) {detail}")

        lines.extend([
            "",
            "--- End of Report ---"
        ])

        return "\n".join(lines)
