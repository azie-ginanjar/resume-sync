"""
Domain Interfaces — Abstract Base Classes for the Repository layer.

These interfaces enforce the Dependency Inversion Principle (DIP).
"""

from abc import ABC, abstractmethod

from src.domain.models import ATSDocumentPayload, TaskStatusResponse


class TaskRepository(ABC):
    """Abstract contract for managing asynchronous task lifecycle."""

    @abstractmethod
    async def create_task(self, task_id: str) -> None:
        """Initialize a new task with 'processing' status and 0% progress."""
        ...

    @abstractmethod
    async def update_progress(self, task_id: str, progress: int) -> None:
        """Update the progress percentage (0-100) of a running task."""
        ...

    @abstractmethod
    async def complete_task(self, task_id: str, result: ATSDocumentPayload) -> None:
        """Mark a task as completed and store the final validated result."""
        ...

    @abstractmethod
    async def fail_task(self, task_id: str, error: str) -> None:
        """Mark a task as failed and store the error message."""
        ...

    @abstractmethod
    async def get_task_status(self, task_id: str) -> TaskStatusResponse | None:
        """Retrieve the current status of a task. Returns None if not found."""
        ...

    @abstractmethod
    async def enqueue_task(self, task_id: str, cv_text: str, jd_text: str) -> None:
        """Enqueue the task payload for the background worker."""
        ...


class CreditRepository(ABC):
    """Abstract contract for managing user credit balances."""

    @abstractmethod
    async def get_balance(self, user_id: str) -> int:
        """Returns the current credit balance for the given user."""
        ...

    @abstractmethod
    async def deduct_credit(self, user_id: str) -> int:
        """Atomically deducts 1 credit. Raises InsufficientCreditsError if 0."""
        ...

    @abstractmethod
    async def add_credits(self, user_id: str, amount: int) -> int:
        """Adds credits to the user's balance after a purchase."""
        ...
