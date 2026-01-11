"""Tests for metrics collection module."""

import sys
import time
import unittest

# Add parent directory to path for imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from core.metrics_collector import MetricsCollector, MetricsSnapshot


class TestMetricsCollector(unittest.TestCase):
    """Test cases for MetricsCollector."""

    def test_start_and_stop_collection(self):
        """Should collect metrics when started and stop cleanly."""
        collector = MetricsCollector(interval_seconds=0.1)
        collector.start_collection()
        time.sleep(0.5)  # Collect a few samples
        session = collector.stop_collection()

        self.assertIsNotNone(session)
        self.assertGreater(len(session.snapshots), 0)

    def test_snapshot_contains_required_metrics(self):
        """Snapshots should contain all required metric fields."""
        collector = MetricsCollector(interval_seconds=0.1)
        collector.start_collection()
        time.sleep(0.3)
        session = collector.stop_collection()

        self.assertGreater(len(session.snapshots), 0)
        snapshot = session.snapshots[0]

        # Verify all required fields exist
        self.assertIsNotNone(snapshot.timestamp)
        self.assertIsNotNone(snapshot.cpu_percent)
        self.assertIsNotNone(snapshot.cpu_per_core)
        self.assertIsNotNone(snapshot.memory_percent)
        self.assertIsNotNone(snapshot.memory_used_mb)
        self.assertIsNotNone(snapshot.memory_available_mb)
        self.assertIsNotNone(snapshot.disk_read_bytes)
        self.assertIsNotNone(snapshot.disk_write_bytes)
        self.assertIsNotNone(snapshot.network_bytes_sent)
        self.assertIsNotNone(snapshot.network_bytes_recv)

    def test_activity_markers(self):
        """Should record activity markers correctly."""
        collector = MetricsCollector()
        collector.start_collection()
        collector.mark_activity("test_activity", "start")
        time.sleep(0.1)
        collector.mark_activity("test_activity", "end")
        session = collector.stop_collection()

        self.assertEqual(len(session.activity_markers), 2)
        self.assertEqual(session.activity_markers[0]["activity"], "test_activity")
        self.assertEqual(session.activity_markers[0]["status"], "start")
        self.assertEqual(session.activity_markers[1]["status"], "end")

    def test_summary_statistics(self):
        """Should calculate summary statistics correctly."""
        collector = MetricsCollector(interval_seconds=0.1)
        collector.start_collection()
        time.sleep(0.5)
        collector.stop_collection()

        summary = collector.get_summary_statistics()

        self.assertIn("cpu", summary)
        self.assertIn("memory", summary)
        self.assertIn("disk_io", summary)
        self.assertIn("network_io", summary)

        # CPU stats should have avg, min, max
        self.assertIn("avg", summary["cpu"])
        self.assertIn("min", summary["cpu"])
        self.assertIn("max", summary["cpu"])

    def test_empty_session_returns_empty_stats(self):
        """Should return empty dict when no data collected."""
        collector = MetricsCollector()
        summary = collector.get_summary_statistics()
        self.assertEqual(summary, {})

    def test_multiple_start_calls_ignored(self):
        """Calling start multiple times should be safe."""
        collector = MetricsCollector(interval_seconds=0.1)
        collector.start_collection()
        collector.start_collection()  # Second call should be ignored
        time.sleep(0.2)
        session = collector.stop_collection()

        self.assertIsNotNone(session)


class TestMetricsSnapshot(unittest.TestCase):
    """Test cases for MetricsSnapshot dataclass."""

    def test_snapshot_creation(self):
        """Should create snapshot with all fields."""
        snapshot = MetricsSnapshot(
            timestamp=time.time(),
            cpu_percent=50.0,
            cpu_per_core=[25.0, 75.0],
            memory_percent=60.0,
            memory_used_mb=8000.0,
            memory_available_mb=8000.0,
            disk_read_bytes=1000,
            disk_write_bytes=2000,
            disk_read_count=10,
            disk_write_count=20,
            network_bytes_sent=5000,
            network_bytes_recv=10000,
            network_packets_sent=50,
            network_packets_recv=100
        )

        self.assertEqual(snapshot.cpu_percent, 50.0)
        self.assertEqual(snapshot.memory_percent, 60.0)
        self.assertEqual(len(snapshot.cpu_per_core), 2)


if __name__ == '__main__':
    unittest.main()
