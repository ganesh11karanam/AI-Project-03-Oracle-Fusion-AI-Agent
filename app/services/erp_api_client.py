import requests
import logging
import time

from app.config import ERP_BASE_URL, REQUEST_TIMEOUT

from app.exceptions import (
    BusinessException,
    IntegrationException
)

from app.correlation_context import get_correlation_id
from app.services.audit_service import insert_audit_event


logger = logging.getLogger("oracle_fusion_ai_agent")


# ==========================================
# ERP AUDIT PERSISTENCE HELPER
# ==========================================

def persist_erp_audit(
    event_type: str,
    outcome: str,
    endpoint: str,
    message: str = None
):
    """
    Persist ERP integration events into SQLite.

    Audit persistence failures are logged but do not
    interrupt the primary ERP integration operation.
    """

    try:

        insert_audit_event(
            event_type=event_type,
            outcome=outcome,
            correlation_id=get_correlation_id(),
            category="ERP_INTEGRATION",
            message=message or f"ERP endpoint: {endpoint}"
        )

    except Exception:

        logger.exception(
            "ERP_AUDIT_PERSISTENCE_FAILED | Event: %s",
            event_type
        )


# ==========================================
# CENTRAL ERP API REQUEST HANDLER
# ==========================================

def _get(endpoint: str):

    url = f"{ERP_BASE_URL}{endpoint}"

    start_time = time.perf_counter()

    logger.info(
        "ERP_API_REQUEST_STARTED | Method: GET | Endpoint: %s",
        endpoint
    )

    persist_erp_audit(
        event_type="ERP_API_REQUEST_STARTED",
        outcome="STARTED",
        endpoint=endpoint
    )

    try:

        response = requests.get(
            url,
            timeout=REQUEST_TIMEOUT
        )

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        # ==================================
        # RESOURCE NOT FOUND
        # ==================================

        if response.status_code == 404:

            logger.warning(
                "ERP_API_RESOURCE_NOT_FOUND | Endpoint: %s | "
                "Status: %s | Duration: %s ms",
                endpoint,
                response.status_code,
                execution_time
            )

            persist_erp_audit(
                event_type="ERP_API_RESOURCE_NOT_FOUND",
                outcome="FAILURE",
                endpoint=endpoint,
                message=f"ERP resource not found: {endpoint}"
            )

            resource_type = endpoint.strip("/").split("/")[0]

            resource_id = endpoint.strip("/").split("/")[-1]

            raise BusinessException(
                message=f"Requested {resource_type} {resource_id} was not found.",
                error_code="RESOURCE_NOT_FOUND",
                category="BUSINESS_ERROR",
                http_status_code=404
            )

        response.raise_for_status()

        result = response.json()

        logger.info(
            "ERP_API_REQUEST_COMPLETED | Method: GET | "
            "Endpoint: %s | Status: %s | Duration: %s ms | Outcome: SUCCESS",
            endpoint,
            response.status_code,
            execution_time
        )

        persist_erp_audit(
            event_type="ERP_API_REQUEST_COMPLETED",
            outcome="SUCCESS",
            endpoint=endpoint,
            message=(
                f"ERP request completed successfully: {endpoint} | "
                f"HTTP status: {response.status_code} | "
                f"Duration: {execution_time} ms"
            )
        )

        return result.get("data")

    # ======================================
    # CONNECTION FAILURE
    # ======================================

    except requests.exceptions.ConnectionError:

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "ERP_API_CONNECTION_FAILED | Endpoint: %s | Duration: %s ms",
            endpoint,
            execution_time
        )

        persist_erp_audit(
            event_type="ERP_API_CONNECTION_FAILED",
            outcome="FAILURE",
            endpoint=endpoint,
            message=f"ERP backend connection failed: {endpoint}"
        )

        raise IntegrationException(
            message="ERP backend is currently unavailable.",
            error_code="ERP_BACKEND_UNAVAILABLE",
            category="INTEGRATION_ERROR",
            http_status_code=503
        )

    # ======================================
    # REQUEST TIMEOUT
    # ======================================

    except requests.exceptions.Timeout:

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "ERP_API_TIMEOUT | Endpoint: %s | Duration: %s ms",
            endpoint,
            execution_time
        )

        persist_erp_audit(
            event_type="ERP_API_TIMEOUT",
            outcome="FAILURE",
            endpoint=endpoint,
            message=(
                f"ERP request timed out: {endpoint} | "
                f"Duration: {execution_time} ms"
            )
        )

        raise IntegrationException(
            message="ERP backend request timed out.",
            error_code="ERP_REQUEST_TIMEOUT",
            category="INTEGRATION_ERROR",
            http_status_code=504
        )

    # ======================================
    # HTTP / OTHER REQUEST FAILURE
    # ======================================

    except requests.exceptions.RequestException:

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "ERP_API_REQUEST_FAILED | Endpoint: %s | Duration: %s ms",
            endpoint,
            execution_time
        )

        persist_erp_audit(
            event_type="ERP_API_REQUEST_FAILED",
            outcome="FAILURE",
            endpoint=endpoint,
            message=(
                f"ERP API request failed: {endpoint} | "
                f"Duration: {execution_time} ms"
            )
        )

        raise IntegrationException(
            message="ERP API request failed.",
            error_code="ERP_API_REQUEST_FAILED",
            category="INTEGRATION_ERROR",
            http_status_code=502
        )


# ==========================================
# INVOICE API
# ==========================================

def get_invoice(invoice_number: str):

    return _get(f"/invoices/{invoice_number}")


# ==========================================
# PAYMENT API
# ==========================================

def get_payment(payment_number: str):

    return _get(f"/payments/{payment_number}")


# ==========================================
# SUPPLIER API
# ==========================================

def get_supplier(supplier_id: str):

    return _get(f"/suppliers/{supplier_id}")


# ==========================================
# ERP CONNECTION HEALTH CHECK
# ==========================================

def check_erp_connection():

    endpoint = "/"
    start_time = time.perf_counter()

    logger.info(
        "ERP_HEALTH_CHECK_STARTED | Endpoint: %s",
        endpoint
    )

    persist_erp_audit(
        event_type="ERP_HEALTH_CHECK_STARTED",
        outcome="STARTED",
        endpoint=endpoint
    )

    try:

        response = requests.get(
            f"{ERP_BASE_URL}{endpoint}",
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "ERP_HEALTH_CHECK_COMPLETED | Status: %s | "
            "Duration: %s ms | Outcome: SUCCESS",
            response.status_code,
            execution_time
        )

        persist_erp_audit(
            event_type="ERP_HEALTH_CHECK_COMPLETED",
            outcome="SUCCESS",
            endpoint=endpoint,
            message=(
                f"ERP health check successful | "
                f"HTTP status: {response.status_code}"
            )
        )

        return response.json()

    except requests.exceptions.RequestException:

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.exception(
            "ERP_HEALTH_CHECK_FAILED | Duration: %s ms",
            execution_time
        )

        persist_erp_audit(
            event_type="ERP_HEALTH_CHECK_FAILED",
            outcome="FAILURE",
            endpoint=endpoint,
            message="ERP health check failed."
        )

        raise IntegrationException(
            message="ERP backend is unavailable.",
            error_code="ERP_BACKEND_UNAVAILABLE",
            category="INTEGRATION_ERROR",
            http_status_code=503
        )