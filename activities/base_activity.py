"""Base activity class for all user activity simulations."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseActivity(ABC):
    """Abstract base class for all activity simulations.

    Activities represent user tasks like sending email, browsing the web,
    or interacting with applications. Each activity tracks its own timing
    and success/failure status.
    """

    @abstractmethod
    def setup(self) -> None:
        """Prepare the activity, such as launching an application.

        This method should handle any initialization needed before
        the activity can be executed.
        """
        pass

    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the activity and return results.

        Returns:
            Dictionary containing at minimum:
            - activity: Name of the activity
            - success: Boolean indicating if activity completed successfully
            - duration_seconds: Time taken to complete the activity
        """
        pass

    @abstractmethod
    def teardown(self) -> None:
        """Clean up after the activity, such as closing applications.

        This method should handle any cleanup needed after the activity
        completes, regardless of success or failure.
        """
        pass

    def run(self, **kwargs) -> Dict[str, Any]:
        """Run the complete activity lifecycle.

        Calls setup, execute, and teardown in sequence, handling
        any exceptions that occur.

        Returns:
            Result dictionary from execute, or error dict if failed
        """
        try:
            self.setup()
            result = self.execute(**kwargs)
            return result
        except Exception as e:
            return {
                "activity": self.__class__.__name__,
                "success": False,
                "error": str(e)
            }
        finally:
            try:
                self.teardown()
            except Exception:
                pass  # Ignore teardown errors
