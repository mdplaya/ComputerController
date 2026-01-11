"""Tests for platform detection module."""

import sys
import unittest
from unittest.mock import patch

# Add parent directory to path for imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from core.platform_detector import PlatformDetector, Platform


class TestPlatformDetector(unittest.TestCase):
    """Test cases for PlatformDetector."""

    def setUp(self):
        """Reset singleton before each test."""
        PlatformDetector.reset()

    def tearDown(self):
        """Reset singleton after each test."""
        PlatformDetector.reset()

    @patch('sys.platform', 'darwin')
    def test_detects_macos(self):
        """Should detect macOS correctly."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.platform, Platform.MACOS)
        self.assertTrue(detector.is_macos)
        self.assertFalse(detector.is_windows)
        self.assertFalse(detector.is_linux)

    @patch('sys.platform', 'win32')
    def test_detects_windows(self):
        """Should detect Windows correctly."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.platform, Platform.WINDOWS)
        self.assertTrue(detector.is_windows)
        self.assertFalse(detector.is_macos)
        self.assertFalse(detector.is_linux)

    @patch('sys.platform', 'linux')
    def test_detects_linux(self):
        """Should detect Linux correctly."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.platform, Platform.LINUX)
        self.assertTrue(detector.is_linux)
        self.assertFalse(detector.is_macos)
        self.assertFalse(detector.is_windows)

    @patch('sys.platform', 'darwin')
    def test_get_mail_app_name_macos(self):
        """Should return correct mail app for macOS."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.get_mail_app_name(), "Mail")

    @patch('sys.platform', 'win32')
    def test_get_mail_app_name_windows(self):
        """Should return correct mail app for Windows."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.get_mail_app_name(), "Mail")

    @patch('sys.platform', 'darwin')
    def test_get_hotkey_modifier_macos(self):
        """Should return command for macOS."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.get_hotkey_modifier(), "command")

    @patch('sys.platform', 'win32')
    def test_get_hotkey_modifier_windows(self):
        """Should return ctrl for Windows."""
        PlatformDetector.reset()
        detector = PlatformDetector()
        self.assertEqual(detector.get_hotkey_modifier(), "ctrl")

    def test_singleton_pattern(self):
        """Should return same instance on multiple calls."""
        detector1 = PlatformDetector()
        detector2 = PlatformDetector()
        self.assertIs(detector1, detector2)


if __name__ == '__main__':
    unittest.main()
