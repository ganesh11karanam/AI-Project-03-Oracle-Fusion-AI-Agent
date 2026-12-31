import logging
import time
from app.routers.audit_router import router as audit_router

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from pydantic import BaseModel, Field

from app.exceptions import (
    ApplicationException,
    BusinessException,
    IntegrationException,
    SystemException
)

from app.agent import process_question
from app.auth import router as auth_router
from app.security import require_roles
from app.logging_config import setup_logging
from app.middleware.request_tracking import RequestTrackingMiddleware
from app.correlation_context import get_correlation_id

from app.services.audit_service import insert_audit_event


# ==========================================
# CENTRAL LOGGING
# ==========================================

logger = setup_logging()


# ==========================================
# APPLICATION AUDIT PERSISTENCE
# ==========================================

def persist_application_audit(
    event_type: str,
    outcome: str,
    request: Request,
    category: str = None,
    message: str = None
):

    correlation_id = (
        getattr(request.state, "correlation_id", None)
        or get_correlation_id()
    )

    try:

        insert_audit_event(
            event_type=event_type,
            outcome=outcome,
            correlation_id=correlation_id,
            category=category or "APPLICATION",
            message=message
        )

    except Exception:

        logger.exception(
            "APPLICATION_AUDIT_PERSISTENCE_FAILED | Event: %s",
            event_type
        )


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Oracle Fusion Enterprise AI Agent",
    description="AI-powered assistant for Oracle Fusion ERP",
    version="1.0.0"
)


# ==========================================
# MIDDLEWARE
# ==========================================

app.add_middleware(RequestTrackingMiddleware)


# ==========================================
# APPLICATION STARTUP
# ==========================================

@app.on_event("startup")
async def application_startup():

    logger.info(
        "Oracle Fusion Enterprise AI Agent started successfully"
    )

    logger.info("Application version: 1.0.0")


# ==========================================
# APPLICATION EXCEPTION HANDLER
# ==========================================

@app.exception_handler(ApplicationException)
async def application_exception_handler(
    request: Request,
    exc: ApplicationException
):

    correlation_id = (
        getattr(request.state, "correlation_id", None)
        or get_correlation_id()
    )

    logger.error(
        "APPLICATION_EXCEPTION | Category: %s | "
        "Error Code: %s | Path: %s | Correlation ID: %s",
        exc.category,
        exc.error_code,
        request.url.path,
        correlation_id
    )

    persist_application_audit(
        event_type="APPLICATION_EXCEPTION",
        outcome="FAILURE",
        request=request,
        category=exc.category,
        message=(
            f"Error code: {exc.error_code} | "
            f"Category: {exc.category} | "
            f"Path: {request.url.path}"
        )
    )

    return JSONResponse(
        status_code=exc.http_status_code,
        content={
            "success": False,
            "error": {
                "code": exc.error_code,
                "category": exc.category,
                "message": exc.message
            },
            "correlation_id": correlation_id
        }
    )


# ==========================================
# GLOBAL HTTP EXCEPTION HANDLER
# ==========================================

@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):

    correlation_id = (
        getattr(request.state, "correlation_id", None)
        or get_correlation_id()
    )

    logger.warning(
        "HTTP_EXCEPTION | Method: %s | Path: %s | "
        "Status: %s | Correlation ID: %s",
        request.method,
        request.url.path,
        exc.status_code,
        correlation_id
    )

    persist_application_audit(
        event_type="HTTP_ERROR",
        outcome="FAILURE",
        request=request,
        category="HTTP",
        message=(
            f"HTTP status: {exc.status_code} | "
            f"Path: {request.url.path}"
        )
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail)
            },
            "correlation_id": correlation_id
        },
        headers=exc.headers
    )


# ==========================================
# REQUEST VALIDATION EXCEPTION HANDLER
# ==========================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    correlation_id = (
        getattr(request.state, "correlation_id", None)
        or get_correlation_id()
    )

    validation_errors = []

    for error in exc.errors():

        validation_errors.append({
            "field": ".".join(
                str(location)
                for location in error.get("loc", [])
                if location != "body"
            ),
            "message": error.get("msg"),
            "type": error.get("type")
        })

    logger.warning(
        "VALIDATION_ERROR | Method: %s | Path: %s | "
        "Errors: %s | Correlation ID: %s",
        request.method,
        request.url.path,
        validation_errors,
        correlation_id
    )

    persist_application_audit(
        event_type="VALIDATION_ERROR",
        outcome="FAILURE",
        request=request,
        category="VALIDATION",
        message=(
            f"Request validation failed | "
            f"Path: {request.url.path} | "
            f"Error count: {len(validation_errors)}"
        )
    )

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "category": "VALIDATION",
                "message": "Request validation failed.",
                "details": validation_errors
            },
            "correlation_id": correlation_id
        }
    )


# ==========================================
# GLOBAL UNHANDLED EXCEPTION HANDLER
# ==========================================

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):

    correlation_id = (
        getattr(request.state, "correlation_id", None)
        or get_correlation_id()
    )

    logger.exception(
        "UNHANDLED_APPLICATION_EXCEPTION | "
        "Method: %s | Path: %s | Correlation ID: %s",
        request.method,
        request.url.path,
        correlation_id
    )

    persist_application_audit(
        event_type="INTERNAL_SERVER_ERROR",
        outcome="FAILURE",
        request=request,
        category="SYSTEM",
        message=(
            f"Unexpected application exception | "
            f"Path: {request.url.path}"
        )
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred."
            },
            "correlation_id": correlation_id
        }
    )


# ==========================================
# AUTHENTICATION ROUTER
# ==========================================

# ==========================================
# AUTHENTICATION AND AUDIT ROUTERS
# ==========================================

app.include_router(auth_router)

app.include_router(audit_router)


# ==========================================
# REQUEST AND RESPONSE MODELS
# ==========================================

class ChatRequest(BaseModel):

    question: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="Question for the Oracle Fusion AI Agent"
    )


class ChatResponse(BaseModel):

    success: bool
    intent: str
    response: object


# ==========================================
# ROOT HEALTH ENDPOINT
# ==========================================

@app.get("/")
def home():

    logger.info("Health check endpoint accessed")

    return {
        "message": "Oracle Fusion AI Agent is running",
        "status": "active"
    }


# ==========================================
# PROTECTED CHAT ENDPOINT
# ==========================================

@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    current_client: dict = Depends(
        require_roles("ERP_VIEWER", "ERP_ADMIN")
    )
):

    start_time = time.perf_counter()

    try:

        logger.info("Chat request received")

        result = process_question(request.question)

        logger.info(
            "Chat request processed successfully | Duration: %.2f ms",
            (time.perf_counter() - start_time) * 1000
        )

        return result

    except ValueError:

        logger.warning(
            "CHAT_VALIDATION_ERROR"
        )

        raise HTTPException(
            status_code=400,
            detail="Invalid chat request."
        )

    except Exception:

        logger.exception(
            "CHAT_PROCESSING_ERROR | Duration: %.2f ms",
            (time.perf_counter() - start_time) * 1000
        )

        raise


# ==========================================
# CONTROLLED EXCEPTION TEST ENDPOINT
# ==========================================

@app.get("/test-error")
def test_error():

    logger.info("Controlled exception test initiated")

    raise RuntimeError(
        "This is a controlled exception for testing"
    )