# KTU Smart Campus — Web App with SQLite Database

A responsive browser-based campus guide prototype for Koforidua Technical University.

## Features
- Leaflet map using OpenStreetMap tiles and approximate KTU campus-area marker
- Browser geolocation with permission prompt and accuracy circle
- Searchable campus directory loaded from a SQLite database
- SQLite database created automatically as `ktu_smart_campus.db` on first run
- Separate administrator portal to add, edit and delete directory facilities
- JSON API endpoints for the directory

## Run on Windows
1. Install Python 3 from https://www.python.org/downloads/ and select **Add Python to PATH**.
2. Extract the project files.
3. Open the project folder in VS Code.
4. Double-click `run_windows.bat`.
5. Open http://127.0.0.1:5000 in Chrome or Edge.
6. Open the separate admin portal at http://127.0.0.1:5000/admin.
7. Keep the terminal open while using the app; press Ctrl+C to stop it.

Live Server alone cannot run the SQLite backend. The Flask server must be running.

## Database
- Engine: SQLite
- File: `ktu_smart_campus.db`, created beside `server.py` on first run.
- Table: `places`
- Five sample KTU facilities are seeded only when the table is empty.
- API: `GET /api/places`, `POST /api/places`, `PUT /api/places/<id>`, `DELETE /api/places/<id>`.

## Admin access
The admin portal is protected with HTTP Basic Authentication. Username: `admin`. The generated password is printed in the server terminal each time it starts. For local development only; add production-grade authentication and HTTPS before deployment.

## Limitations
- Facility entrance coordinates and walking routes require verified campus survey data.
- Map tiles and Leaflet assets require internet access.
- Browser geolocation requires localhost or HTTPS and user permission.
- This prototype has not been tested on the user's Windows computer.
