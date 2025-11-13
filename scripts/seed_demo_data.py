#!/usr/bin/env python3
"""
Seed demo data into Firebase (Firestore or Realtime Database) for:
- users
- past_location
- past_activity

Usage:
  python scripts/seed_demo_data.py [--db firestore|rtdb] [--dry-run]

Environment:
  FIREBASE_DB_TYPE: overrides database type when --db not provided (default: firestore)
  FIREBASE_CREDENTIALS or GOOGLE_APPLICATION_CREDENTIALS: path to service account json
  FIREBASE_DATABASE_URL: required for RTDB
"""
import argparse
import json
import os
import sys
from typing import Dict

# Ensure project root on path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv

load_dotenv()

# Import firebase-admin components here (after sys.path manipulation)
import firebase_admin
from firebase_admin import db as rtdb
from firebase_admin import firestore

from app.firebase import _init_firebase  # reuse initialization

DATA: Dict[str, Dict] = {
    "users": {
        "user_001": {"name": "John Doe", "email": "john@example.com"},
        "user_002": {"name": "Jane Smith", "email": "jane@example.com"},
    },
    "past_location": {
        "location_001": {"user_id": "user_001", "location": "Kandy", "duration": "3 days"},
        "location_002": {"user_id": "user_002", "location": "Colombo", "duration": "2 days"},
    },
    "past_activity": {
        "activity_001": {"user_id": "user_001", "activity": "Hiking", "duration": "5 hours"},
        "activity_002": {"user_id": "user_002", "activity": "Swimming", "duration": "2 hours"},
    },
}


def seed_firestore(dry_run: bool = False) -> None:
    client = firestore.client()

    for collection_name, docs in DATA.items():
        for doc_id, payload in docs.items():
            if dry_run:
                print(f"[DRY-RUN] Firestore set: {collection_name}/{doc_id} => {json.dumps(payload)}")
            else:
                client.collection(collection_name).document(doc_id).set(payload)
                print(f"[OK] Firestore set: {collection_name}/{doc_id}")


def seed_rtdb(dry_run: bool = False) -> None:
    database_url = os.getenv("FIREBASE_DATABASE_URL")
    if not database_url:
        raise RuntimeError("FIREBASE_DATABASE_URL must be set for Realtime Database")

    for top_key, docs in DATA.items():
        ref = rtdb.reference(f"/{top_key}")
        if dry_run:
            print(f"[DRY-RUN] RTDB set: /{top_key} => {json.dumps(docs)}")
        else:
            ref.set(docs)
            print(f"[OK] RTDB set: /{top_key}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed demo data into Firebase")
    parser.add_argument("--db", choices=["firestore", "rtdb"], help="Database type (overrides env)")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without writing")
    args = parser.parse_args()

    db_type = (args.db or os.getenv("FIREBASE_DB_TYPE", "firestore")).lower()

    # Initialize Firebase app (reuse project helper)
    _init_firebase()

    if db_type == "firestore":
        seed_firestore(dry_run=args.dry_run)
    elif db_type == "rtdb":
        seed_rtdb(dry_run=args.dry_run)
    else:
        print(f"Unsupported db type: {db_type}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
