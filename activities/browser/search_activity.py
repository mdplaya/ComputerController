"""Web search activity for browser testing."""

import time
from typing import Dict, Any, List, Optional

import pyautogui

from activities.base_activity import BaseActivity
from core.platform_detector import PlatformDetector


class SearchActivity(BaseActivity):
    """Perform search queries and measure response times.

    Simulates a user performing web searches in the browser,
    recording the time taken for each search.
    """

    DEFAULT_QUERIES = [
        "CrowdStrike endpoint protection",
        "Python automation testing",
        "system performance monitoring",
        "cross platform development",
        "enterprise security software"
    ]

    def __init__(self, queries: Optional[List[str]] = None):
        """Initialize search activity.

        Args:
            queries: List of search queries (uses defaults if not provided)
        """
        self.detector = PlatformDetector()
        self.queries = queries or self.DEFAULT_QUERIES

    def setup(self) -> None:
        """No setup needed - assumes browser is already open."""
        pass

    def execute(self, **kwargs) -> List[Dict[str, Any]]:
        """Execute search queries.

        Returns:
            List of result dictionaries, one per search query
        """
        results = []
        modifier = self.detector.get_hotkey_modifier()

        for query in self.queries:
            start_time = time.time()

            # Focus address bar / search
            pyautogui.hotkey(modifier, 'l')
            time.sleep(0.3)

            # Clear existing text
            pyautogui.hotkey(modifier, 'a')
            time.sleep(0.1)

            # Type search query
            pyautogui.write(query, interval=0.02)
            pyautogui.press('enter')

            # Wait for search results
            time.sleep(4)

            elapsed = time.time() - start_time
            results.append({
                "activity": "web_search",
                "query": query,
                "duration_seconds": elapsed,
                "success": True
            })

            # Small delay between searches
            time.sleep(2)

        return results

    def teardown(self) -> None:
        """No teardown needed - browser stays open for next activity."""
        pass
