"""Platform detection module for cross-platform support."""

import sys
from enum import Enum
from typing import Optional


class Platform(Enum):
    """Supported platforms."""
    MACOS = "darwin"
    WINDOWS = "win32"
    LINUX = "linux"
    UNKNOWN = "unknown"


class PlatformDetector:
    """Detects current platform and provides platform-specific configurations.

    Implemented as a singleton to ensure consistent platform detection throughout
    the application lifecycle.
    """

    _instance: Optional["PlatformDetector"] = None

    def __new__(cls) -> "PlatformDetector":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._platform = cls._detect_platform()
        return cls._instance

    @staticmethod
    def _detect_platform() -> Platform:
        """Detect the current operating system."""
        system = sys.platform.lower()
        if system == "darwin":
            return Platform.MACOS
        elif system == "win32":
            return Platform.WINDOWS
        elif system.startswith("linux"):
            return Platform.LINUX
        return Platform.UNKNOWN

    @property
    def platform(self) -> Platform:
        """Get the detected platform."""
        return self._platform

    @property
    def is_macos(self) -> bool:
        """Check if running on macOS."""
        return self._platform == Platform.MACOS

    @property
    def is_windows(self) -> bool:
        """Check if running on Windows."""
        return self._platform == Platform.WINDOWS

    @property
    def is_linux(self) -> bool:
        """Check if running on Linux."""
        return self._platform == Platform.LINUX

    def get_mail_app_name(self) -> str:
        """Get the native mail app name for the current platform."""
        if self.is_macos:
            return "Mail"
        elif self.is_windows:
            return "Mail"  # Windows Mail app
        raise NotImplementedError(f"Mail not supported on {self._platform}")

    def get_default_browser(self) -> str:
        """Get the default browser name for the current platform."""
        if self.is_macos:
            return "Safari"
        elif self.is_windows:
            return "Microsoft Edge"
        raise NotImplementedError(f"Browser not supported on {self._platform}")

    def get_hotkey_modifier(self) -> str:
        """Get the primary hotkey modifier for the current platform."""
        if self.is_macos:
            return "command"
        return "ctrl"  # Windows and Linux use Ctrl

    @classmethod
    def reset(cls) -> None:
        """Reset the singleton instance. Used for testing."""
        cls._instance = None
