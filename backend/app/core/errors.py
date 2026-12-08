"""Domain errors mapped to HTTP responses by the API layer."""


class AppError(Exception):
    """Base class for expected application failures."""


class NotFoundError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class DebateClosedError(AppError):
    def __init__(self, message: str = "This debate is already closed.") -> None:
        super().__init__(message)
        self.message = message


class DebateEmptyError(AppError):
    def __init__(
        self,
        message: str = "Add at least one argument before requesting analysis.",
    ) -> None:
        super().__init__(message)
        self.message = message


class AnalysisExistsError(AppError):
    def __init__(self, message: str = "This debate already has an analysis.") -> None:
        super().__init__(message)
        self.message = message


class ProviderConfigError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class LLMOutputError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
