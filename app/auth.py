
from fastapi import APIRouter, Form, HTTPException, status

from app.config import (
    OAUTH_CLIENT_ID,
    OAUTH_CLIENT_SECRET,
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
    OAUTH_CLIENT_ROLE
)

from app.security import create_access_token
from app.security_audit import log_security_event


router = APIRouter(tags=["Authentication"])


@router.post("/token")
def generate_token(
    grant_type: str = Form(...),
    client_id: str = Form(...),
    client_secret: str = Form(...),
    scope: str = Form(default="")
):

    # Validate OAuth grant type

    if grant_type != "client_credentials":

        log_security_event(
            event="OAUTH_AUTHENTICATION",
            outcome="FAILURE",
            client_id=client_id,
            reason="Unsupported grant type"
        )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported grant type"
        )

    # Validate client credentials

    if (
        client_id != OAUTH_CLIENT_ID
        or client_secret != OAUTH_CLIENT_SECRET
    ):

        log_security_event(
            event="OAUTH_AUTHENTICATION",
            outcome="FAILURE",
            client_id=client_id,
            reason="Invalid client credentials"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Convert requested scopes into a list

    requested_scopes = scope.split() if scope else []

    # Generate JWT access token

    access_token = create_access_token(
        subject=client_id,
        client_id=client_id,
        role=OAUTH_CLIENT_ROLE,
        scopes=requested_scopes
    )

    # Record successful authentication

    log_security_event(
        event="OAUTH_AUTHENTICATION",
        outcome="SUCCESS",
        client_id=client_id,
        role=OAUTH_CLIENT_ROLE
    )

    # Return OAuth 2.0 token response

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "scope": scope
    }
