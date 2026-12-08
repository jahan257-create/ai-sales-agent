
class AppError(Exception):
    """Base exception for application errors."""


class NotFoundError(AppError):
    def __init__(self, resource: str, key: str):
        self.resource = resource
        self.key = key
        super().__init__(
            f"{resource} not found with key '{key}'"
        )


class ConflictError(AppError):
    def __init__(self, resource: str, key: str):
        self.resource = resource
        self.key = key
        super().__init__(
            f"Conflict with '{resource}' and key '{key}'"
        )
class LLMUnavailableError(AppError):
    """Raised when the LLM provider fails or rejects the request."""