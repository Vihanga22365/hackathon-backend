import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

import firebase_admin
from firebase_admin import credentials
from firebase_admin import db as rtdb
from firebase_admin import firestore

_app_initialized = False


def _init_firebase() -> None:
    global _app_initialized
    if _app_initialized:
        return

    cred_path = os.getenv("FIREBASE_CREDENTIALS") or os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if firebase_admin._apps:
        _app_initialized = True
        return

    if cred_path and os.path.exists(cred_path):
        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(cred, {
            # RTDB needs databaseURL if used; Firestore does not use this.
            "databaseURL": os.getenv("FIREBASE_DATABASE_URL")
        })
    else:
        # Fall back to ADC (e.g., if running in GCP)
        cred = credentials.ApplicationDefault()
        firebase_admin.initialize_app(cred, {
            "databaseURL": os.getenv("FIREBASE_DATABASE_URL")
        })
    _app_initialized = True


def save_travel_request(data: Dict[str, Any], session_id: str, db_type: str = "firestore") -> str:
    """Persist the travel request to Firebase. Returns the created id/key.

    db_type: 'firestore' (default) or 'rtdb'
    """
    _init_firebase()

    now = datetime.now(timezone.utc)
    payload = {
        **data,
        "savedAt": now.isoformat(),
    }

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/travel_requests")
        item_id = f"{session_id}-{uuid.uuid4().hex[:8]}"
        ref.child(item_id).set(payload)
        return item_id

    # Default: Firestore
    client = firestore.client()
    col = client.collection("travel_requests")
    doc_id = f"{session_id}-{uuid.uuid4().hex[:8]}"
    col.document(doc_id).set(payload)
    return doc_id


def get_travel_requests_by_session(session_id: str, db_type: str = "firestore") -> List[Dict[str, Any]]:
    _init_firebase()

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/travel_requests")
        snapshot = ref.get() or {}
        out: List[Dict[str, Any]] = []
        for key, val in snapshot.items():
            if isinstance(val, dict) and val.get("sessionId") == session_id:
                item = {"id": key, **val}
                out.append(item)
        return out

    client = firestore.client()
    col = client.collection("travel_requests")
    docs = col.where("sessionId", "==", session_id).stream()
    return [{"id": d.id, **(d.to_dict() or {})} for d in docs]
