from contextvars import ContextVar


# Stores the correlation ID for the current request
correlation_id_context: ContextVar[str] = ContextVar(
    "correlation_id",
    default=None
)


def set_correlation_id(correlation_id: str):
    """
    Set correlation ID for the current execution context.
    """
    return correlation_id_context.set(correlation_id)


def get_correlation_id():
    """
    Retrieve correlation ID from the current execution context.
    """
    return correlation_id_context.get()


def reset_correlation_id(token):
    """
    Reset correlation ID after request processing.
    """
    correlation_id_context.reset(token)