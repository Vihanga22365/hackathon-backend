import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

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


def get_users(db_type: str = "firestore") -> List[Dict[str, Any]]:
    """Fetch all users from Firebase.

    db_type: 'firestore' (default) or 'rtdb'
    Returns a list of dicts with an 'id' field for the document/key id.
    """
    _init_firebase()

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/users")
        snapshot = ref.get() or {}
        out: List[Dict[str, Any]] = []
        for key, val in snapshot.items():
            if isinstance(val, dict):
                item = {"id": key, **val}
                out.append(item)
        return out

    # Default: Firestore
    client = firestore.client()
    col = client.collection("users")
    docs = col.stream()
    return [{"id": d.id, **(d.to_dict() or {})} for d in docs]


def get_user_by_id(user_id: str, db_type: str = "firestore") -> Optional[Dict[str, Any]]:
    """Fetch a single user by id from Firebase.

    Returns a dict with 'id' and fields if found; otherwise None.
    """
    _init_firebase()

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/users").child(user_id)
        data = ref.get()
        if isinstance(data, dict):
            return {"id": user_id, **data}
        return None

    # Default: Firestore
    client = firestore.client()
    doc_ref = client.collection("users").document(user_id)
    snap = doc_ref.get()
    if snap.exists:
        return {"id": snap.id, **(snap.to_dict() or {})}
    return None


def create_user(data: Dict[str, Any], db_type: str = "firestore") -> str:
    """Create a user document/record. Returns created id.

    If 'id' is present in data, uses it; otherwise generates a uuid-like id.
    """
    _init_firebase()

    # Determine id
    item_id = data.get("id") or uuid.uuid4().hex[:12]
    payload = {k: v for k, v in data.items() if k != "id"}

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/users")
        ref.child(item_id).set(payload)
        return item_id

    client = firestore.client()
    client.collection("users").document(item_id).set(payload)
    return item_id


def create_past_location(data: Dict[str, Any], db_type: str = "firestore") -> str:
    """Create a past_location record. Returns created id."""
    _init_firebase()
    item_id = data.get("id") or uuid.uuid4().hex[:12]
    payload = {k: v for k, v in data.items() if k != "id"}

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/past_location")
        ref.child(item_id).set(payload)
        return item_id

    client = firestore.client()
    client.collection("past_location").document(item_id).set(payload)
    return item_id


def create_past_activity(data: Dict[str, Any], db_type: str = "firestore") -> str:
    """Create a past_activity record. Returns created id."""
    _init_firebase()
    item_id = data.get("id") or uuid.uuid4().hex[:12]
    payload = {k: v for k, v in data.items() if k != "id"}

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/past_activity")
        ref.child(item_id).set(payload)
        return item_id

    client = firestore.client()
    client.collection("past_activity").document(item_id).set(payload)
    return item_id


def list_past_location_by_user(user_id: str, db_type: str = "firestore") -> List[Dict[str, Any]]:
    """Return all past_location items for a user_id."""
    _init_firebase()

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/past_location")
        snapshot = ref.get() or {}
        out: List[Dict[str, Any]] = []
        for key, val in snapshot.items():
            if isinstance(val, dict) and val.get("user_id") == user_id:
                out.append({"id": key, **val})
        return out

    client = firestore.client()
    col = client.collection("past_location")
    docs = col.where("user_id", "==", user_id).stream()
    return [{"id": d.id, **(d.to_dict() or {})} for d in docs]


def list_past_activity_by_user(user_id: str, db_type: str = "firestore") -> List[Dict[str, Any]]:
    """Return all past_activity items for a user_id."""
    _init_firebase()

    if db_type.lower() == "rtdb":
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")
        ref = rtdb.reference("/past_activity")
        snapshot = ref.get() or {}
        out: List[Dict[str, Any]] = []
        for key, val in snapshot.items():
            if isinstance(val, dict) and val.get("user_id") == user_id:
                out.append({"id": key, **val})
        return out

    client = firestore.client()
    col = client.collection("past_activity")
    docs = col.where("user_id", "==", user_id).stream()
    return [{"id": d.id, **(d.to_dict() or {})} for d in docs]
