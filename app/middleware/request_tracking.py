
import uuid
import logging

from app.correlation_context import (
    set_correlation_id,
    reset_correlation_id
)


logger = logging.getLogger("oracle_fusion_ai_agent")


class RequestTrackingMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        # Process only HTTP requests
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        print("========== REQUEST MIDDLEWARE EXECUTED ==========")

        # Read incoming correlation ID
        headers = dict(scope.get("headers", []))

        correlation_id = headers.get(
            b"x-correlation-id"
        )

        # Generate ID if caller did not provide one
        if correlation_id:
            correlation_id = correlation_id.decode("utf-8")
        else:
            correlation_id = str(uuid.uuid4())

        # Store correlation ID in request scope
        scope.setdefault("state", {})["correlation_id"] = correlation_id

        # Set correlation context
        context_token = set_correlation_id(correlation_id)

        logger.info(
            "Incoming request received | Method: %s | Path: %s",
            scope.get("method"),
            scope.get("path")
        )

        async def send_with_correlation_id(message):

            # Add correlation ID to HTTP response headers
            if message["type"] == "http.response.start":

                response_headers = list(
                    message.get("headers", [])
                )

                response_headers.append(
                    (
                        b"x-correlation-id",
                        correlation_id.encode("utf-8")
                    )
                )

                message["headers"] = response_headers

                logger.info(
                    "Request completed | Method: %s | Path: %s | Status: %s",
                    scope.get("method"),
                    scope.get("path"),
                    message.get("status")
                )

            await send(message)

        try:

            await self.app(
                scope,
                receive,
                send_with_correlation_id
            )

        except Exception:

            logger.exception(
                "Request processing failed | Method: %s | Path: %s",
                scope.get("method"),
                scope.get("path")
            )

            raise

        finally:

            # Reset context after request processing
            reset_correlation_id(context_token)
