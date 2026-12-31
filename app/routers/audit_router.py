from datetime import datetime

from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.security import require_roles

from app.services.audit_service import get_audit_events


# ==========================================
# AUDIT ROUTER CONFIGURATION
# ==========================================

router = APIRouter(
    prefix="/audit",
    tags=["Audit Management"]
)


# ==========================================
# GET AUDIT EVENTS
# ==========================================

@router.get("/events")
def retrieve_audit_events(

    correlation_id: Optional[str] = Query(
        default=None,
        description="Filter by correlation ID"
    ),

    client_id: Optional[str] = Query(
        default=None,
        description="Filter by client ID"
    ),

    event_type: Optional[str] = Query(
        default=None,
        description="Filter by event type"
    ),

    outcome: Optional[str] = Query(
        default=None,
        description="Filter by outcome: SUCCESS, FAILURE or STARTED"
    ),

    start_date: Optional[datetime] = Query(
        default=None,
        description="Filter events from this timestamp"
    ),

    end_date: Optional[datetime] = Query(
        default=None,
        description="Filter events until this timestamp"
    ),

    limit: int = Query(
        default=50,
        ge=1,
        le=200,
        description="Maximum number of records"
    ),

    offset: int = Query(
        default=0,
        ge=0,
        description="Number of records to skip"
    ),

    current_client: dict = Depends(
        require_roles("ERP_ADMIN")
    )

):

    """
    Retrieve audit events with filtering and pagination.

    Access restricted to ERP_ADMIN.
    """

    # Validate date range

    if start_date and end_date:

        if start_date > end_date:

            from fastapi import HTTPException

            raise HTTPException(
                status_code=400,
                detail="start_date cannot be later than end_date."
            )

    # Convert datetime values to ISO format

    start_date_value = (
        start_date.isoformat()
        if start_date else None
    )

    end_date_value = (
        end_date.isoformat()
        if end_date else None
    )

    # Retrieve audit records

    result = get_audit_events(
        correlation_id=correlation_id,
        client_id=client_id,
        event_type=event_type,
        outcome=outcome,
        start_date=start_date_value,
        end_date=end_date_value,
        limit=limit,
        offset=offset
    )

    return {
        "success": True,

        "filters": {
            "correlation_id": correlation_id,
            "client_id": client_id,
            "event_type": event_type,
            "outcome": outcome,
            "start_date": start_date_value,
            "end_date": end_date_value
        },

        "pagination": {
            "total_records": result["total_records"],
            "limit": result["limit"],
            "offset": result["offset"],
            "returned_records": len(result["records"])
        },

        "records": result["records"],

        "requested_by": current_client.get("client_id")
    }