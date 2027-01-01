# Project status

## Implemented
- Responsive KTU Smart Campus web interface.
- Flask backend with SQLite persistence.
- Facility directory loaded through a JSON API.
- Separate admin page supports adding, editing and deleting facilities.
- Windows launcher installs Flask and starts the local server.

## Run
Double-click `run_windows.bat`, then open http://127.0.0.1:5000. Admin portal: http://127.0.0.1:5000/admin.

## Database
SQLite file `ktu_smart_campus.db` is created on first run. Five sample facilities are seeded only when the table is empty.

## Limitations
- Admin uses basic authentication for local development only.
- Facility pins and walking routes need verified coordinates/path data.
- Map assets and tiles require internet.
- Not yet tested on the user's Windows computer.
