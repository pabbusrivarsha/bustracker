# Bus Tracker — Driver Backend

Python + Flask backend for the bus tracking system.

## Files
| File | Purpose |
|------|---------|
| main.py | Entry point — run this |
| config.py | All app settings |
| database.py | DB connection + table creation |
| models.py | Data classes |
| auth.py | Driver login / logout / register |
| trip.py | Start / stop trip, update status |
| gps.py | GPS location updates |
| alerts.py | Emergency alerts |

## Setup & Run

### 1. Install dependencies
```
pip install -r requirements.txt
```

### 2. Set up environment
```
cp .env.example .env
```
Edit `.env` and set your `SECRET_KEY`.

### 3. Create the database
```
python database.py
```

### 4. Run the app
```
python main.py
```
App runs at: http://127.0.0.1:5000

## API Endpoints

### Auth
- `POST /register` — register a driver
- `POST /login` — driver login
- `POST /logout` — driver logout

### Trip
- `POST /trip/start` — start a trip `{"bus_id": "B01", "route_id": "R01"}`
- `POST /trip/end` — end active trip
- `POST /trip/status` — update status `{"status": "on_time"}` or `"delayed"` or `"reached"`
- `GET  /trip/current` — get current active trip

### GPS
- `POST /gps/update` — send location `{"latitude": 13.08, "longitude": 80.27}`
- `GET  /gps/latest/<bus_id>` — get latest position for a bus

### Alerts
- `POST /alert/emergency` — send emergency alert
- `GET  /alert/list` — list unresolved alerts (admin)
- `POST /alert/resolve/<id>` — resolve an alert (admin)

## Database Tables
- `drivers` — driver accounts
- `trips` — trip records
- `gps_logs` — location history
- `emergency_alerts` — SOS events
- `bus_status` — on time / delayed / reached logs
- `student_pickup` — boarding records
