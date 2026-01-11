"""Email activity modules."""

from core.platform_detector import PlatformDetector


def get_email_activity():
    """Factory function to return platform-appropriate email activity."""
    detector = PlatformDetector()

    if detector.is_macos:
        from .mac_mail import MacMailActivity
        return MacMailActivity()
    elif detector.is_windows:
        from .windows_mail import WindowsMailActivity
        return WindowsMailActivity()
    else:
        raise NotImplementedError(f"Email not supported on {detector.platform}")
