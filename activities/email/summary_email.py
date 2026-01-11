"""Summary email sender for test reports."""

import os
import re
import subprocess
import time
from datetime import datetime
from typing import Dict, Any

import pyautogui

from core.platform_detector import PlatformDetector


class SummaryEmailSender:
    """Sends test summary email using native mail apps.

    Automates sending the final test report via the platform's
    native email application.
    """

    # Basic email validation pattern
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

    def __init__(self, recipient: str = "dwayne@softwebsolutions.net"):
        """Initialize summary email sender.

        Args:
            recipient: Email address to send summary to

        Raises:
            ValueError: If email address format is invalid
        """
        self.detector = PlatformDetector()

        # Validate email address format
        if not self.EMAIL_PATTERN.match(recipient):
            raise ValueError(f"Invalid email address format: '{recipient}'")
        self.recipient = recipient

    def send_summary(self, report_body: str) -> Dict[str, Any]:
        """Send summary email with test results.

        Args:
            report_body: Plain text report to include in email body

        Returns:
            Result dictionary with timing and success status
        """
        test_date = datetime.now().strftime("%Y-%m-%d")
        subject = f"Crowd Strike test {test_date}"

        if self.detector.is_macos:
            return self._send_via_mac_mail(subject, report_body)
        elif self.detector.is_windows:
            return self._send_via_windows_mail(subject, report_body)
        else:
            raise NotImplementedError(
                f"Platform {self.detector.platform} not supported"
            )

    def _send_via_mac_mail(self, subject: str, body: str) -> Dict[str, Any]:
        """Send email using Mac Mail app.

        Args:
            subject: Email subject line
            body: Email body text

        Returns:
            Result dictionary
        """
        start_time = time.time()

        # Open Mail app
        subprocess.run(["open", "-a", "Mail"], check=True)
        time.sleep(2)

        # New message
        pyautogui.hotkey('command', 'n')
        time.sleep(1)

        # Recipient
        pyautogui.write(self.recipient, interval=0.02)
        pyautogui.press('tab')
        time.sleep(0.3)

        # Skip CC
        pyautogui.press('tab')

        # Subject
        pyautogui.write(subject, interval=0.02)
        pyautogui.press('tab')
        time.sleep(0.3)

        # Body - handle newlines
        for line in body.split('\n'):
            pyautogui.write(line, interval=0.005)
            pyautogui.press('enter')

        time.sleep(0.5)

        # Send
        pyautogui.hotkey('command', 'shift', 'd')

        elapsed = time.time() - start_time

        return {
            "activity": "send_summary_email",
            "recipient": self.recipient,
            "subject": subject,
            "duration_seconds": elapsed,
            "success": True
        }

    def _send_via_windows_mail(self, subject: str, body: str) -> Dict[str, Any]:
        """Send email using Windows Mail app.

        Args:
            subject: Email subject line
            body: Email body text

        Returns:
            Result dictionary
        """
        start_time = time.time()

        # Open Mail app via URI scheme
        # Use os.startfile on Windows to avoid shell=True security concerns
        try:
            os.startfile("ms-mail:")
        except (AttributeError, OSError):
            # Fallback for non-Windows or if startfile fails
            subprocess.run(["cmd", "/c", "start", "", "ms-mail:"], check=True)
        time.sleep(3)

        # New message (Ctrl+N)
        pyautogui.hotkey('ctrl', 'n')
        time.sleep(1)

        # Recipient
        pyautogui.write(self.recipient, interval=0.02)
        pyautogui.press('tab')
        time.sleep(0.3)

        # Subject
        pyautogui.write(subject, interval=0.02)
        pyautogui.press('tab')
        time.sleep(0.3)

        # Body
        for line in body.split('\n'):
            pyautogui.write(line, interval=0.005)
            pyautogui.press('enter')

        time.sleep(0.5)

        # Send (Ctrl+Enter)
        pyautogui.hotkey('ctrl', 'enter')

        elapsed = time.time() - start_time

        return {
            "activity": "send_summary_email",
            "recipient": self.recipient,
            "subject": subject,
            "duration_seconds": elapsed,
            "success": True
        }
