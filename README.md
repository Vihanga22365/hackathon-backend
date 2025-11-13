# Hackathon Travel API

FastAPI service that accepts a travel request JSON and saves it to Firebase (Firestore by default; optional Realtime Database).

## Endpoints

- `GET /health` – quick health check
- `POST /travel-requests` – accepts the JSON payload (see below) and stores it
- `GET /travel-requests/{sessionId}` – fetches entries for a session

## JSON schema example

```json
{
  "destination": "Ella",
  "travelDates": {
    "from": "2025-12-20",
    "to": "2025-12-25"
  },
  "interests": ["hiking", "tea culture", "local cuisine"],
  "budgetRange": {"min": 50, "max": 200},
  "groupSize": 2,
  "languagePreference": "English",
  "locationCoordinates": {"lat": 6.8667, "lon": 81.0460},
  "authToken": "...",
  "sessionId": "usr_12345_session"
}
```

## Setup

1. Create a Firebase project (e.g., `hackathon2-cd1b4`) and enable Firestore (Native mode). Optionally set up Realtime Database if you prefer it.
2. Create a Service Account in Firebase console (Project Settings → Service accounts → Generate new private key). Download the JSON file.
3. Put the JSON in the project root as `serviceAccountKey.json` (or anywhere) and set an environment variable pointing to it.

Environment variables supported:

- `FIREBASE_DB_TYPE` – `firestore` (default) or `rtdb`
- `FIREBASE_CREDENTIALS` – path to your Service Account JSON (alternative to `GOOGLE_APPLICATION_CREDENTIALS`)
- `FIREBASE_DATABASE_URL` – required only for Realtime Database (e.g., `https://<project-id>.firebaseio.com`)

You can copy `.env.example` to `.env` and adjust when using a .env loader, or export vars in your shell.

## Run locally

```bash
# macOS / zsh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Point creds to your downloaded service account JSON
export FIREBASE_CREDENTIALS=$(pwd)/serviceAccountKey.json
# Optional: if using RTDB
# export FIREBASE_DB_TYPE=rtdb
# export FIREBASE_DATABASE_URL=https://hackathon2-cd1b4.firebaseio.com

uvicorn app.main:app --reload --port 8000
```

## Try it

```bash
curl -X POST http://127.0.0.1:8000/travel-requests \
  -H 'Content-Type: application/json' \
  -d '{
    "destination": "Ella",
    "travelDates": {"from": "2025-12-20", "to": "2025-12-25"},
    "interests": ["hiking", "tea culture", "local cuisine"],
    "budgetRange": {"min": 50, "max": 200},
    "groupSize": 2,
    "languagePreference": "English",
    "locationCoordinates": {"lat": 6.8667, "lon": 81.0460},
    "authToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "sessionId": "usr_12345_session"
  }'
```

## Notes on security

- The `authToken` field is stored as provided. In production, consider verifying it or omitting it from storage depending on your auth model.
- Never commit your service account JSON; `.gitignore` excludes `serviceAccountKey.json` by default.
