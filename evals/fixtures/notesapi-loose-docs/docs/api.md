# API reference

Endpoints (all under /notes):

- POST /notes — create. Body: {title, body}.
- GET /notes — list. Pass ?include_archived=true for everything.
- DELETE /notes/{id} — remove a note permanently.

Auth: none yet, planned for v1.0.
