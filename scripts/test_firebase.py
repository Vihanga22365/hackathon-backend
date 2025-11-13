#!/usr/bin/env python3

import os
import sys
from datetime import datetime, timezone

# Add project root to path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv

load_dotenv()

def test_firebase_connection():
    print("Testing Firebase connection...")
    
    # Check environment variables
    credentials_path = os.getenv("FIREBASE_CREDENTIALS") or os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    db_type = os.getenv("FIREBASE_DB_TYPE", "firestore")
    
    print(f"FIREBASE_DB_TYPE: {db_type}")
    print(f"FIREBASE_CREDENTIALS: {credentials_path}")
    
    if credentials_path and not os.path.exists(credentials_path):
        print(f"ERROR: Credentials file not found at {credentials_path}")
        return False
    
    try:
        from app.firebase import save_travel_request

        # Test data
        test_data = {
            "destination": "Test Location",
            "travelDates": {"from": "2025-12-20", "to": "2025-12-25"},
            "interests": ["test"],
            "budgetRange": {"min": 50, "max": 100},
            "groupSize": 1,
            "languagePreference": "English",
            "locationCoordinates": {"lat": 0.0, "lon": 0.0},
            "authToken": "test-token",
            "sessionId": "test-session"
        }
        
        print("Attempting to save test document...")
        doc_id = save_travel_request(test_data, "test-session", db_type=db_type)
        print(f"SUCCESS: Saved document with ID: {doc_id}")
        return True
        
    except Exception as e:
        print(f"ERROR: Firebase connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_firebase_connection()
    sys.exit(0 if success else 1)