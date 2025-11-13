import os
import sys
from datetime import date

# Ensure project root is on sys.path for local script execution
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.models import TravelRequest


def main():
    sample = {
        "destination": "Ella",
        "travelDates": {"from": "2025-12-20", "to": "2025-12-25"},
        "interests": ["hiking", "tea culture", "local cuisine"],
        "budgetRange": {"min": 50, "max": 200},
        "groupSize": 2,
        "languagePreference": "English",
        "locationCoordinates": {"lat": 6.8667, "lon": 81.0460},
        "authToken": "REDACTED",
        "sessionId": "usr_12345_session",
    }

    model = TravelRequest(**sample)
    assert model.travelDates.start == date(2025, 12, 20)
    assert model.travelDates.end == date(2025, 12, 25)
    print("Pydantic validation OK. Parsed model:")
    print(model.model_dump())


if __name__ == "__main__":
    main()
