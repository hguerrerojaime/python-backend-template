class ApplicationError(Exception):
    """Base class for all application-specific errors."""

    pass


class GatewayError(ApplicationError):
    """Base class for errors related to external integrations."""

    pass
