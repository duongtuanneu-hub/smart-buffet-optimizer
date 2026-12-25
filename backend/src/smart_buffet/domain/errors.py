"""Errors callers are expected to handle.

Messages never repeat what a diner declared, so they are safe to log or return.
"""


class SmartBuffetError(Exception):
    """Base class for every expected error."""


class ValidationError(SmartBuffetError):
    """The input breaks a rule. `field` names the offending field, never its value."""

    def __init__(self, field: str, message: str) -> None:
        super().__init__(f"{field}: {message}")
        self.field = field
        self.message = message


class NotFoundError(SmartBuffetError):
    """A restaurant, ticket tier or dish does not exist."""


class ConflictError(SmartBuffetError):
    """The change contradicts what is already recorded."""
