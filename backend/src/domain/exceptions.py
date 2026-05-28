"""
Domain Exceptions.

Business-level exceptions raised by the service and repository layers.
These are mapped to HTTP responses in the API layer.
"""


class InsufficientCreditsError(Exception):
    """Raised when a user attempts to generate a task with 0 credits."""
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id
        super().__init__(f"User '{user_id}' has insufficient credits.")


class TaskNotFoundError(Exception):
    """Raised when a task_id does not exist in the repository."""
    def __init__(self, task_id: str) -> None:
        self.task_id = task_id
        super().__init__(f"Task '{task_id}' not found.")


class InvalidWebhookSignatureError(Exception):
    """Raised when a LemonSqueezy webhook signature cannot be verified."""
    pass


class FileProcessingError(Exception):
    """Raised when a CV file cannot be parsed or text cannot be extracted."""
    pass
