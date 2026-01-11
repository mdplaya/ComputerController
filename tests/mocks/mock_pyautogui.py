"""Mock pyautogui module for testing without GUI interaction."""

from typing import List, Tuple, Any, Optional


class MockPyAutoGUI:
    """Mock implementation of pyautogui for testing.

    Records all actions for later verification without
    actually performing GUI operations.
    """

    def __init__(self):
        self.actions: List[Tuple[str, Any]] = []

    def hotkey(self, *keys: str) -> None:
        """Record hotkey press."""
        self.actions.append(("hotkey", keys))

    def write(self, text: str, interval: float = 0.0) -> None:
        """Record text typing."""
        self.actions.append(("write", text))

    def press(self, key: str) -> None:
        """Record key press."""
        self.actions.append(("press", key))

    def click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        """Record mouse click."""
        self.actions.append(("click", (x, y)))

    def moveTo(self, x: int, y: int) -> None:
        """Record mouse move."""
        self.actions.append(("moveTo", (x, y)))

    def reset(self) -> None:
        """Clear all recorded actions."""
        self.actions = []

    def get_action_count(self, action_type: str) -> int:
        """Count actions of a specific type."""
        return sum(1 for a in self.actions if a[0] == action_type)

    def get_actions_of_type(self, action_type: str) -> List[Any]:
        """Get all actions of a specific type."""
        return [a[1] for a in self.actions if a[0] == action_type]
