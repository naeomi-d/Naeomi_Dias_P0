class AuthenticationError(Exception):
    """Base exception for authentication errors."""


class InvalidCredentialsError(AuthenticationError):
    """Raised when login credentials are invalid."""


class DuplicateEmailError(AuthenticationError):
    """Raised when an email is already registered."""


class InactiveUserError(AuthenticationError):
    """Raised when an inactive user attempts to log in."""