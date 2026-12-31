
import logging

from app.correlation_context import get_correlation_id

from app.services.audit_service import insert_audit_event


logger = logging.getLogger("oracle_fusion_ai_agent")


def log_security_event(
    event: str,
    outcome: str,
    client_id: str = None,
    role: str = None,
    reason: str = None
):
    """
    Record authentication and authorization security events.

    Events are persisted in SQLite and written to the
    central application log.

    Sensitive information such as passwords, JWT tokens
    and client secrets must never be logged.
    """

    correlation_id = get_correlation_id()

    audit_data = {
        "event": event,
        "outcome": outcome,
        "client_id": client_id,
        "role": role,
        "reason": reason,
        "correlation_id": correlation_id
    }

    # ======================================
    # APPLICATION LOGGING
    # ======================================

    if outcome == "SUCCESS":

        logger.info(
            "SECURITY_AUDIT | %s",
            audit_data
        )

    else:

        logger.warning(
            "SECURITY_AUDIT | %s",
            audit_data
        )

    # ======================================
    # SQLITE AUDIT PERSISTENCE
    # ======================================

    try:

        insert_audit_event(
            event_type=event,
            outcome=outcome,
            correlation_id=correlation_id,
            client_id=client_id,
            role=role,
            category="SECURITY",
            message=reason
        )

    except Exception:

        logger.exception(
            "SECURITY_AUDIT_PERSISTENCE_FAILED | Event: %s",
            event
        )
