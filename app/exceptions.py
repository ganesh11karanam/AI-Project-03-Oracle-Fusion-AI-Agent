
class ApplicationException(Exception):
    """
    Base exception for enterprise AI application.
    """

    def __init__(
        self,
        message: str,
        error_code: str,
        category: str,
        http_status_code: int
    ):

        self.message = message
        self.error_code = error_code
        self.category = category
        self.http_status_code = http_status_code

        super().__init__(message)


class BusinessException(ApplicationException):
    """
    Business-level failures.
    """

    pass


class IntegrationException(ApplicationException):
    """
    External system and integration failures.
    """

    pass


class SystemException(ApplicationException):
    """
    Internal application failures.
    """

    pass
