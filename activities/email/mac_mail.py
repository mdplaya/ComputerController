"""Mac Mail automation activity."""

import subprocess
import time
from typing import Dict, Any

import pyautogui

from activities.base_activity import BaseActivity


class MacMailActivity(BaseActivity):
    """Automates sending email via Mac Mail application.

    Uses pyautogui to simulate keyboard interactions with the native
    Mac Mail application.
    """

    APP_NAME = "Mail"

    def setup(self) -> None:
        """Launch Mac Mail application."""
        subprocess.run(["open", "-a", self.APP_NAME], check=True)
        time.sleep(3)  # Wait for app to launch

    def execute(
        self,
        recipient: str,
        subject: str,
        body: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Compose and send email via Mac Mail.

        Args:
            recipient: Email address of the recipient
            subject: Email subject line
            body: Email body text

        Returns:
            Dictionary with activity results including timing
        """
        start_time = time.time()

        # New message: Cmd+N
        pyautogui.hotkey('command', 'n')
        time.sleep(1)

        # Type recipient
        pyautogui.write(recipient, interval=0.02)
        pyautogui.press('tab')
        time.sleep(0.5)

        # Skip CC field
        pyautogui.press('tab')

        # Type subject
        pyautogui.write(subject, interval=0.02)
        pyautogui.press('tab')
        time.sleep(0.5)

        # Type body - handle newlines
        for line in body.split('\n'):
            pyautogui.write(line, interval=0.01)
            pyautogui.press('enter')

        time.sleep(0.5)

        # Send email: Cmd+Shift+D
        pyautogui.hotkey('command', 'shift', 'd')

        elapsed = time.time() - start_time

        return {
            "activity": "send_email",
            "platform": "macos",
            "app": self.APP_NAME,
            "recipient": recipient,
            "subject": subject,
            "duration_seconds": elapsed,
            "success": True
        }

    def teardown(self) -> None:
        """Hide Mail app after sending."""
        pyautogui.hotkey('command', 'h')  # Hide application
        time.sleep(0.5)
