import os
from datetime import date, datetime, timezone
from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

# Load environment variables from .env file
load_dotenv()

from .firebase import get_travel_requests_by_session, save_travel_request
from .models import TravelRequest, TravelRequestResponse


def serialize_for_firebase(data):
    """Convert datetime.date objects to ISO strings for Firestore compatibility"""
    if isinstance(data, dict):
        result = {}
        for key, value in data.items():
            result[key] = serialize_for_firebase(value)
        return result
    elif isinstance(data, list):
        return [serialize_for_firebase(item) for item in data]
    elif isinstance(data, date):  # datetime.date objects
        return data.isoformat()
    else:
        return data

APP_NAME = "Hackathon Travel API"
DB_TYPE = os.getenv("FIREBASE_DB_TYPE", "firestore").lower()

app = FastAPI(title=APP_NAME, version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok", "db": DB_TYPE}


@app.post("/travel-requests", response_model=TravelRequestResponse, status_code=201)
def create_travel_request(req: TravelRequest):
    try:
        # Persist to Firebase; consider masking authToken in logs if you add logging.
        raw_data = req.model_dump(by_alias=True)
        firebase_data = serialize_for_firebase(raw_data)
        doc_id = save_travel_request(firebase_data, req.sessionId, db_type=DB_TYPE)
        return TravelRequestResponse(id=doc_id, sessionId=req.sessionId, savedAt=datetime.now(timezone.utc))
    except Exception as e:
        # In production, avoid leaking details; log internally.
        raise HTTPException(status_code=500, detail=f"Failed to save travel request: {e}")


@app.get("/travel-requests/{session_id}")
def list_travel_requests(session_id: str) -> List[dict]:
    try:
        items = get_travel_requests_by_session(session_id, db_type=DB_TYPE)
        return JSONResponse(content=items)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch travel requests: {e}")
