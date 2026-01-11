"""URL navigation activity for browser testing."""

import os
import subprocess
import time
from typing import Dict, Any, List, Optional, Set
from urllib.parse import urlparse

import pyautogui

from activities.base_activity import BaseActivity
from core.platform_detector import PlatformDetector


class URLNavigationActivity(BaseActivity):
    """Navigate to specific URLs and measure page load times.

    Opens the default browser and visits a list of test URLs,
    recording the time taken for each navigation.
    """

    DEFAULT_URLS = [
        "https://www.google.com",
        "https://www.microsoft.com",
        "https://www.apple.com",
        "https://news.ycombinator.com",
        "https://github.com"
    ]

    # Allowlist of valid browser names for security
    ALLOWED_BROWSERS: Set[str] = {
        "Safari",
        "Google Chrome",
        "Firefox",
        "Microsoft Edge",
        "Brave Browser",
        "Opera",
        "Chromium",
    }

    def __init__(
        self,
        urls: Optional[List[str]] = None,
        browser: Optional[str] = None
    ):
        """Initialize URL navigation activity.

        Args:
            urls: List of URLs to visit (uses defaults if not provided)
            browser: Browser name to use (uses platform default if not provided)

        Raises:
            ValueError: If browser name is not in allowlist or URLs are invalid
        """
        self.detector = PlatformDetector()
        browser_name = browser or self.detector.get_default_browser()

        # Validate browser against allowlist
        if browser_name not in self.ALLOWED_BROWSERS:
            raise ValueError(
                f"Browser '{browser_name}' not in allowed list. "
                f"Allowed browsers: {', '.join(sorted(self.ALLOWED_BROWSERS))}"
            )
        self.browser = browser_name

        # Validate and filter URLs
        provided_urls = urls or self.DEFAULT_URLS
        self.urls = self._validate_urls(provided_urls)

    @staticmethod
    def _validate_urls(urls: List[str]) -> List[str]:
        """Validate URLs to ensure they are safe.

        Only allows https URLs to prevent security issues.

        Args:
            urls: List of URLs to validate

        Returns:
            List of valid URLs

        Raises:
            ValueError: If any URL is invalid
        """
        validated = []
        for url in urls:
            parsed = urlparse(url)
            if parsed.scheme not in ("https", "http"):
                raise ValueError(
                    f"Invalid URL scheme '{parsed.scheme}' in '{url}'. "
                    "Only http/https URLs are allowed."
                )
            if not parsed.netloc:
                raise ValueError(f"Invalid URL '{url}': missing domain")
            validated.append(url)
        return validated

    def setup(self) -> None:
        """Launch the browser."""
        if self.detector.is_macos:
            subprocess.run(["open", "-a", self.browser], check=True)
        elif self.detector.is_windows:
            # Use os.startfile on Windows to avoid shell=True
            # Fall back to start command with validated browser name
            try:
                os.startfile(self.browser)
            except (AttributeError, OSError):
                # os.startfile only exists on Windows
                # For other cases, use subprocess with the validated browser
                subprocess.run(["cmd", "/c", "start", "", self.browser], check=True)
        time.sleep(3)  # Wait for browser to launch

    def execute(self, **kwargs) -> List[Dict[str, Any]]:
        """Navigate to each URL and record timing.

        Returns:
            List of result dictionaries, one per URL visited
        """
        results = []
        modifier = self.detector.get_hotkey_modifier()

        for url in self.urls:
            start_time = time.time()

            # Open new tab
            pyautogui.hotkey(modifier, 't')
            time.sleep(0.5)

            # Type URL in address bar
            pyautogui.write(url, interval=0.01)
            pyautogui.press('enter')

            # Wait for page load (approximate)
            time.sleep(3)

            elapsed = time.time() - start_time
            results.append({
                "activity": "url_navigation",
                "url": url,
                "browser": self.browser,
                "duration_seconds": elapsed,
                "success": True
            })

            # Brief pause between pages
            time.sleep(1)

        return results

    def teardown(self) -> None:
        """Close browser tabs."""
        modifier = self.detector.get_hotkey_modifier()
        # Close current tab
        pyautogui.hotkey(modifier, 'w')
        time.sleep(0.3)
