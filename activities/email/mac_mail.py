"""Mac Mail automation activity."""

import subprocess
import time
from typing import Dict, Any

from activities.base_activity import BaseActivity


class MacMailActivity(BaseActivity):
    """Automates sending email via Mac Mail application.

    Uses AppleScript for reliable automation of the native Mac Mail application.
    """

    APP_NAME = "Mail"

    def _run_applescript(self, script: str) -> subprocess.CompletedProcess:
        """Execute an AppleScript command.

        Args:
            script: AppleScript code to execute

        Returns:
            CompletedProcess with result
        """
        return subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True
        )

    def _escape_for_applescript(self, text: str) -> str:
        """Escape special characters for AppleScript string.

        Args:
            text: Text to escape

        Returns:
            Escaped text safe for AppleScript
        """
        # Escape backslashes first, then quotes
        return text.replace("\\", "\\\\").replace('"', '\\"')

    def setup(self) -> None:
        """Launch Mac Mail application."""
        self._run_applescript('tell application "Mail" to activate')
        time.sleep(2)  # Wait for app to launch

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

        # Escape special characters for AppleScript
        escaped_recipient = self._escape_for_applescript(recipient)
        escaped_subject = self._escape_for_applescript(subject)
        escaped_body = self._escape_for_applescript(body)

        # AppleScript to compose and send email
        script = f'''
tell application "Mail"
    activate
    set newMessage to make new outgoing message with properties {{subject:"{escaped_subject}", content:"{escaped_body}", visible:true}}
    tell newMessage
        make new to recipient at end of to recipients with properties {{address:"{escaped_recipient}"}}
        send
    end tell
end tell
'''

        result = self._run_applescript(script)

        elapsed = time.time() - start_time

        success = result.returncode == 0

        return {
            "activity": "send_email",
            "platform": "macos",
            "app": self.APP_NAME,
            "recipient": recipient,
            "subject": subject,
            "duration_seconds": elapsed,
            "success": success,
            "error": result.stderr if not success else None
        }

    def teardown(self) -> None:
        """Hide Mail app after sending."""
        self._run_applescript('tell application "System Events" to set visible of process "Mail" to false')
        time.sleep(0.5)
