from __future__ import annotations

import os
from datetime import date, datetime, timezone
from typing import List

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from .firebase import (create_past_activity, create_past_location, create_user,
                       get_travel_requests_by_session, get_user_by_id,
                       get_users, list_past_activity_by_user,
                       list_past_location_by_user, save_travel_request)
from .models import (PastActivityCreate, PastActivityResponse,
                     PastLocationCreate, PastLocationResponse, TravelRequest,
                     TravelRequestResponse, UserCreate, UserResponse)

# ------------------------------------------------------------------------------
# Configuration for routes
# ------------------------------------------------------------------------------

APP_VERSION = "0.1.0"
DB_TYPE = os.getenv("FIREBASE_DB_TYPE", "firestore").lower()

router = APIRouter()


# ------------------------------------------------------------------------------
# Utilities
# ------------------------------------------------------------------------------

def serialize_for_firebase(data):
    """Convert datetime.date objects to ISO strings for Firestore compatibility."""
    if isinstance(data, dict):
        return {k: serialize_for_firebase(v) for k, v in data.items()}
    if isinstance(data, list):
        return [serialize_for_firebase(item) for item in data]
    if isinstance(data, date):
        return data.isoformat()
    return data


# ------------------------------------------------------------------------------
# Routes
# ------------------------------------------------------------------------------

@router.get("/health")
def health():
    return {"status": "ok", "db": DB_TYPE, "version": APP_VERSION}


@router.get("/users")
def list_users() -> List[dict]:
    """List all users from the backing Firebase database."""
    try:
        items = get_users(db_type=DB_TYPE)
        return JSONResponse(content=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch users: {e}")


@router.get("/users/{user_id}")
def get_user(user_id: str) -> dict:
    """Fetch a single user by id. Returns 404 if not found."""
    try:
        user = get_user_by_id(user_id, db_type=DB_TYPE)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return JSONResponse(content=user)
    except HTTPException:
        # re-raise 404
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch user: {e}")


@router.get("/users/{user_id}/past-location")
def get_user_past_location(user_id: str) -> List[dict]:
    """List past locations for a given user."""
    try:
        items = list_past_location_by_user(user_id, db_type=DB_TYPE)
        return JSONResponse(content=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch past locations: {e}")


@router.get("/users/{user_id}/past-activity")
def get_user_past_activity(user_id: str) -> List[dict]:
    """List past activities for a given user."""
    try:
        items = list_past_activity_by_user(user_id, db_type=DB_TYPE)
        return JSONResponse(content=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch past activities: {e}")


@router.post("/past-location", response_model=PastLocationResponse, status_code=201)
def create_past_location_endpoint(body: PastLocationCreate):
    try:
        payload = body.model_dump()
        item_id = create_past_location(payload, db_type=DB_TYPE)
        return PastLocationResponse(id=item_id, **payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create past location: {e}")


@router.post("/past-activity", response_model=PastActivityResponse, status_code=201)
def create_past_activity_endpoint(body: PastActivityCreate):
    try:
        payload = body.model_dump()
        item_id = create_past_activity(payload, db_type=DB_TYPE)
        return PastActivityResponse(id=item_id, **payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create past activity: {e}")


@router.post("/users", response_model=UserResponse, status_code=201)
def create_user_endpoint(body: UserCreate):
    try:
        payload = body.model_dump()
        item_id = create_user(payload, db_type=DB_TYPE)
        return UserResponse(id=item_id, name=payload["name"], email=payload["email"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create user: {e}")


@router.post("/travel-requests", response_model=TravelRequestResponse, status_code=201)
def create_travel_request(req: TravelRequest):
    """
    Create and persist a travel request.
    Returns: TravelRequestResponse with generated id and savedAt timestamp.
    """
    try:
        raw_data = req.model_dump(by_alias=True)  # pydantic v2
        firebase_data = serialize_for_firebase(raw_data)
        doc_id = save_travel_request(firebase_data, req.sessionId, db_type=DB_TYPE)
        return TravelRequestResponse(
            id=doc_id,
            sessionId=req.sessionId,
            savedAt=datetime.now(timezone.utc),
        )
    except Exception as e:
        # Avoid leaking sensitive details in production—log internally instead.
        raise HTTPException(status_code=500, detail=f"Failed to save travel request: {e}")


@router.get("/travel-requests/{session_id}")
def list_travel_requests(session_id: str) -> List[dict]:
    """
    List all travel requests for a given session.
    """
    try:
        items = get_travel_requests_by_session(session_id, db_type=DB_TYPE)
        return JSONResponse(content=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch travel requests: {e}")
