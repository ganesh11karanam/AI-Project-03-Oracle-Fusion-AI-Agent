
import jwt

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES
)

from app.security_audit import log_security_event


# --------------------------------------------------
# JWT Configuration Validation
# --------------------------------------------------

if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing from environment configuration."
    )


# --------------------------------------------------
# HTTP Bearer Authentication
# --------------------------------------------------

bearer_scheme = HTTPBearer(auto_error=False)


# --------------------------------------------------
# Generate JWT Access Token
# --------------------------------------------------

def create_access_token(
    subject: str,
    client_id: str,
    role: str,
    scopes: Optional[list[str]] = None
) -> str:

    """
    Generate a signed JWT access token containing role information.
    """

    issued_at = datetime.now(timezone.utc)

    expires_at = issued_at + timedelta(
        minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": subject,
        "client_id": client_id,
        "role": role,
        "scope": scopes or [],
        "iat": issued_at,
        "exp": expires_at
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token


# --------------------------------------------------
# Validate and Decode JWT Access Token
# --------------------------------------------------

def decode_access_token(token: str) -> dict:

    """
    Validate JWT signature and expiration.
    Return decoded claims when valid.
    """

    try:

        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        if not payload.get("sub"):

            log_security_event(
                event="JWT_VALIDATION",
                outcome="FAILURE",
                reason="Subject claim missing"
            )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: subject missing.",
                headers={"WWW-Authenticate": "Bearer"}
            )

        if not payload.get("client_id"):

            log_security_event(
                event="JWT_VALIDATION",
                outcome="FAILURE",
                reason="Client ID claim missing"
            )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: client ID missing.",
                headers={"WWW-Authenticate": "Bearer"}
            )

        return payload

    except jwt.ExpiredSignatureError:

        log_security_event(
            event="JWT_VALIDATION",
            outcome="FAILURE",
            reason="Access token expired"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except jwt.InvalidTokenError:

        log_security_event(
            event="JWT_VALIDATION",
            outcome="FAILURE",
            reason="Invalid JWT"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )


# --------------------------------------------------
# Authenticate Incoming API Requests
# --------------------------------------------------

def get_current_client(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        bearer_scheme
    )
) -> dict:

    """
    Validate the Bearer token supplied by the API client.
    """

    if credentials is None:

        log_security_event(
            event="API_AUTHENTICATION",
            outcome="FAILURE",
            reason="Bearer token missing"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a Bearer token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if credentials.scheme.lower() != "bearer":

        log_security_event(
            event="API_AUTHENTICATION",
            outcome="FAILURE",
            reason="Invalid authentication scheme"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Decode and validate JWT

    claims = decode_access_token(credentials.credentials)

    return claims


# --------------------------------------------------
# Role-Based Access Control
# --------------------------------------------------

def require_roles(*allowed_roles):

    """
    Create a dependency that allows only specified roles.
    """

    def role_checker(
        current_client: dict = Depends(get_current_client)
    ) -> dict:

        client_role = current_client.get("role")
        client_id = current_client.get("client_id")

        # Existing debugging statements retained

        print("\n========== RBAC DEBUG ==========")
        print("CLIENT ID:", client_id)
        print("TOKEN ROLE:", client_role)
        print("ALLOWED ROLES:", allowed_roles)
        print("================================\n")

        if client_role not in allowed_roles:

            log_security_event(
                event="RBAC_AUTHORIZATION",
                outcome="FAILURE",
                client_id=client_id,
                role=client_role,
                reason="Insufficient role permissions"
            )

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource."
            )

        log_security_event(
            event="RBAC_AUTHORIZATION",
            outcome="SUCCESS",
            client_id=client_id,
            role=client_role,
            reason="Role authorization successful"
        )

        return current_client

    return role_checker
