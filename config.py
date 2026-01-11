"""Configuration settings for CrowdStrike Performance Testing POC."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class TestConfig:
    """Test configuration settings.

    All timing values are in seconds unless otherwise noted.
    """

    # Duration settings (in minutes)
    default_test_duration_minutes: int = 20
    min_test_duration_minutes: int = 15
    max_test_duration_minutes: int = 30

    # Metrics collection interval (seconds)
    metrics_interval_seconds: float = 1.0

    # Email settings
    summary_email_recipient: str = "dwayne@softwebsolutions.net"
    summary_email_subject_prefix: str = "Crowd Strike test"

    # URLs to test
    urls_to_test: List[str] = field(default_factory=lambda: [
        "https://www.google.com",
        "https://www.microsoft.com",
        "https://www.apple.com",
        "https://news.ycombinator.com",
        "https://github.com"
    ])

    # Search queries to test
    search_queries: List[str] = field(default_factory=lambda: [
        "CrowdStrike endpoint protection",
        "Python automation testing",
        "system performance monitoring",
        "cross platform development",
        "enterprise security software"
    ])

    # Timing delays (seconds)
    app_launch_delay: float = 3.0
    between_activities_delay: float = 5.0
    between_cycles_delay: float = 30.0
    page_load_wait: float = 3.0
    typing_interval: float = 0.02


# Default configuration instance
DEFAULT_CONFIG = TestConfig()
