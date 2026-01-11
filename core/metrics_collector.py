"""System metrics collection module using psutil."""

import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import psutil


@dataclass
class MetricsSnapshot:
    """Single snapshot of system metrics at a point in time."""
    timestamp: float
    cpu_percent: float
    cpu_per_core: List[float]
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_read_bytes: int
    disk_write_bytes: int
    disk_read_count: int
    disk_write_count: int
    network_bytes_sent: int
    network_bytes_recv: int
    network_packets_sent: int
    network_packets_recv: int


@dataclass
class MetricsSession:
    """Collection of metrics over a testing session."""
    start_time: datetime
    end_time: Optional[datetime] = None
    snapshots: List[MetricsSnapshot] = field(default_factory=list)
    activity_markers: List[Dict] = field(default_factory=list)


class MetricsCollector:
    """Collects system performance metrics using psutil.

    Runs a background thread that periodically captures system metrics
    including CPU, memory, disk I/O, and network I/O.
    """

    def __init__(self, interval_seconds: float = 1.0):
        """Initialize the metrics collector.

        Args:
            interval_seconds: Time between metric snapshots (default 1 second)
        """
        self.interval = interval_seconds
        self.session: Optional[MetricsSession] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._baseline_disk: Optional[Tuple[int, int, int, int]] = None
        self._baseline_network: Optional[Tuple[int, int, int, int]] = None
        self._lock = threading.Lock()

    def start_collection(self) -> None:
        """Start background metrics collection."""
        if self._running:
            return

        # Capture baseline for cumulative counters
        disk_io = psutil.disk_io_counters()
        net_io = psutil.net_io_counters()

        if disk_io:
            self._baseline_disk = (
                disk_io.read_bytes,
                disk_io.write_bytes,
                disk_io.read_count,
                disk_io.write_count
            )
        else:
            self._baseline_disk = (0, 0, 0, 0)

        if net_io:
            self._baseline_network = (
                net_io.bytes_sent,
                net_io.bytes_recv,
                net_io.packets_sent,
                net_io.packets_recv
            )
        else:
            self._baseline_network = (0, 0, 0, 0)

        self.session = MetricsSession(start_time=datetime.now())
        self._running = True
        self._thread = threading.Thread(target=self._collect_loop, daemon=True)
        self._thread.start()

    def stop_collection(self) -> Optional[MetricsSession]:
        """Stop collection and return session data."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        if self.session:
            self.session.end_time = datetime.now()
        return self.session

    def mark_activity(self, activity_name: str, status: str = "start") -> None:
        """Mark when an activity starts or ends for correlation with metrics.

        Args:
            activity_name: Name of the activity being marked
            status: Either "start" or "end"
        """
        with self._lock:
            if self.session:
                self.session.activity_markers.append({
                    "timestamp": time.time(),
                    "activity": activity_name,
                    "status": status
                })

    def _collect_loop(self) -> None:
        """Background collection loop that runs until stopped."""
        # Initialize CPU percent (first call returns 0)
        psutil.cpu_percent(interval=None)

        while self._running:
            snapshot = self._take_snapshot()
            with self._lock:
                if self.session:
                    self.session.snapshots.append(snapshot)
            time.sleep(self.interval)

    def _take_snapshot(self) -> MetricsSnapshot:
        """Take a single metrics snapshot."""
        cpu = psutil.cpu_percent(interval=None)
        cpu_cores = psutil.cpu_percent(interval=None, percpu=True)
        mem = psutil.virtual_memory()

        disk = psutil.disk_io_counters()
        net = psutil.net_io_counters()

        # Calculate delta from baseline for cumulative counters
        if disk and self._baseline_disk:
            disk_read_bytes = disk.read_bytes - self._baseline_disk[0]
            disk_write_bytes = disk.write_bytes - self._baseline_disk[1]
            disk_read_count = disk.read_count - self._baseline_disk[2]
            disk_write_count = disk.write_count - self._baseline_disk[3]
        else:
            disk_read_bytes = disk_write_bytes = disk_read_count = disk_write_count = 0

        if net and self._baseline_network:
            net_bytes_sent = net.bytes_sent - self._baseline_network[0]
            net_bytes_recv = net.bytes_recv - self._baseline_network[1]
            net_packets_sent = net.packets_sent - self._baseline_network[2]
            net_packets_recv = net.packets_recv - self._baseline_network[3]
        else:
            net_bytes_sent = net_bytes_recv = net_packets_sent = net_packets_recv = 0

        return MetricsSnapshot(
            timestamp=time.time(),
            cpu_percent=cpu,
            cpu_per_core=cpu_cores,
            memory_percent=mem.percent,
            memory_used_mb=mem.used / (1024 * 1024),
            memory_available_mb=mem.available / (1024 * 1024),
            disk_read_bytes=disk_read_bytes,
            disk_write_bytes=disk_write_bytes,
            disk_read_count=disk_read_count,
            disk_write_count=disk_write_count,
            network_bytes_sent=net_bytes_sent,
            network_bytes_recv=net_bytes_recv,
            network_packets_sent=net_packets_sent,
            network_packets_recv=net_packets_recv
        )

    def get_summary_statistics(self) -> Dict:
        """Calculate summary statistics from the session.

        Returns:
            Dictionary containing aggregated metrics including averages,
            min/max values, and totals for I/O operations.
        """
        if not self.session or not self.session.snapshots:
            return {}

        snapshots = self.session.snapshots
        cpu_values = [s.cpu_percent for s in snapshots]
        mem_values = [s.memory_percent for s in snapshots]

        duration = None
        if self.session.end_time:
            duration = (self.session.end_time - self.session.start_time).total_seconds()

        last_snapshot = snapshots[-1]

        return {
            "duration_seconds": duration,
            "sample_count": len(snapshots),
            "cpu": {
                "avg": sum(cpu_values) / len(cpu_values),
                "max": max(cpu_values),
                "min": min(cpu_values)
            },
            "memory": {
                "avg": sum(mem_values) / len(mem_values),
                "max": max(mem_values),
                "min": min(mem_values)
            },
            "disk_io": {
                "total_read_mb": last_snapshot.disk_read_bytes / (1024 * 1024),
                "total_write_mb": last_snapshot.disk_write_bytes / (1024 * 1024),
                "read_operations": last_snapshot.disk_read_count,
                "write_operations": last_snapshot.disk_write_count
            },
            "network_io": {
                "total_sent_mb": last_snapshot.network_bytes_sent / (1024 * 1024),
                "total_recv_mb": last_snapshot.network_bytes_recv / (1024 * 1024),
                "packets_sent": last_snapshot.network_packets_sent,
                "packets_recv": last_snapshot.network_packets_recv
            }
        }
