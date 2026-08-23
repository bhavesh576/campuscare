# CampusCare
## AI-Assisted Campus Grievance Management System

CampusCare is a lightweight full-stack hackathon prototype that helps students report campus problems and helps administrators understand, prioritize, route, and resolve them.

A student can report a problem such as:

> There is water leaking from the ceiling in classroom C204.

CampusCare converts that unstructured description into an actionable complaint:

- Category: Plumbing
- Department: Facilities
- Priority: High
- Hazard: No
- Location: C Wing
- Room: C204
- Status: Open
- Analysis source: Local Smart Analysis

The complaint is stored in a SQLite database, shown to the student, made available to the administrator, displayed on the campus map, and tracked through its lifecycle.

---

## 1. Features

### Student features

- Student login
- Personal dashboard
- Complaint statistics
- Search and status filtering
- Report a new campus issue
- Automatic complaint analysis
- Category and department routing
- Priority calculation
- Hazard detection
- Possible duplicate detection
- Complaint details page
- Status timeline
- Campus issue map
- Campus blueprint view
- Profile and analysis settings
- Logout

### Administrator features

- Admin login
- Admin dashboard
- View all complaints
- Search complaints
- Filter complaints by status
- High-priority and hazard visibility
- Department workload summary
- Complaint details
- Update complaint status
- Status history creation
- Department reassignment API
- Dashboard analytics API
- Map view of active complaints

### Smart analysis features

- Local rule-based analysis that works without an API key
- Category detection
- Department routing
- Severity and priority handling
- Hazard detection
- Keyword extraction
- Lightweight token/Jaccard duplicate detection
- Optional server-side OpenAI-compatible analysis attempt
- Automatic fallback to local analysis if AI fails, times out, or is not configured
- Analysis source shown as either `AI` or `Local Smart Analysis`

### Map features

- Interactive Leaflet/OpenStreetMap issue map
- Fixed campus demonstration coordinates
- Priority-colored issue markers
- Hazard marker highlighting
- Marker popups
- Active issues list
- Clicking an active issue focuses its marker
- Refresh button
- Supplied campus blueprint image
- Toggle between Interactive Issue Map and Campus Blueprint

The map is a campus issue visualization. It is not GPS tracking and does not request geolocation permissions.

---

## 2. Technology stack

### Frontend

- HTML5
- CSS3
- Vanilla JavaScript
- Leaflet.js for the interactive map
- OpenStreetMap tiles for the interactive map

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- HTTPX for optional AI requests
- Python standard-library HTTP proxy for local development

### Database

- SQLite
- Database file is created automatically on first backend startup
- Seed users and complaints are inserted only when the database is empty

SQLite was selected for this hackathon version because it works on a normal laptop without requiring a separate MySQL server installation.

---

## 3. Folder structure

```text
CampusCare/
│
├── frontend/
│   ├── index.html                 Login page
│   ├── student-dashboard.html     Student dashboard
│   ├── report.html                Report complaint page
│   ├── issue.html                 Complaint details page
│   ├── admin.html                 Admin dashboard
│   ├── map.html                   Campus map page
│   ├── settings.html              Settings page
│   ├── server.py                  Local frontend server and API proxy
│   │
│   ├── css/
│   │   └── style.css              Shared responsive styling
│   │
│   ├── js/
│   │   ├── app.js                 Shared API, auth, shell and UI helpers
│   │   ├── auth.js                Login handling
│   │   ├── student.js              Student dashboard
│   │   ├── report.js               Complaint submission
│   │   ├── issue.js                Complaint details and status update
│   │   ├── admin.js                Admin dashboard
│   │   ├── map.js                  Leaflet map and blueprint toggle
│   │   └── settings.js             Profile/settings view
│   │
│   └── assets/
│       └── campus-map.png          Supplied campus blueprint
│
├── backend/
│   ├── main.py                    FastAPI app, models, routes and services
│   ├── requirements.txt            Python dependencies
│   ├── .env.example                Environment variable template
│   └── campuscare.db               Created automatically; not included in ZIP
│
├── run.bat                         Windows helper script
├── .gitignore
└── README.md
```

---

## 4. Requirements

Install the following before running:

- Python 3.10 or newer
- pip
- A modern web browser
- Internet access only if using OpenStreetMap tiles or an external AI provider

The core complaint analysis works without internet.

---

## 5. Backend setup

Open a terminal in the project folder.

### Windows

```bat
cd CampusCare\backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### macOS/Linux

```bash
cd CampusCare/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The backend will be available at:

```text
http://127.0.0.1:8000
```

Health check:

```text
http://127.0.0.1:8000/api/health
```

Expected response:

```json
{
  "ok": true,
  "service": "CampusCare"
}
```

The first startup automatically creates:

```text
backend/campuscare.db
```

It also seeds the demo users and complaints when no users exist.

---

## 6. Frontend setup

Open a second terminal.

### Recommended local command

```bash
cd CampusCare/frontend
python server.py
```

Then open:

```text
http://localhost:5500
```

The included `frontend/server.py` serves the frontend and proxies `/api/...` requests to the backend at `http://127.0.0.1:8000`.

This avoids browser CORS and localhost problems during local development.

### Custom ports

The frontend proxy supports environment variables:

```bash
PORT=5501 BACKEND_URL=http://127.0.0.1:8001 python server.py
```

On Windows PowerShell:

```powershell
$env:PORT="5501"
$env:BACKEND_URL="http://127.0.0.1:8001"
python server.py
```

The frontend JavaScript uses the relative API path:

```text
/api
```

Do not open the HTML using `file://`. Use the local frontend server.

---

## 7. Windows quick start

The root folder includes `run.bat`.

Double-click it, or run:

```bat
cd CampusCare
run.bat
```

It opens separate command windows for the backend and frontend.

If the script is blocked by local policies, use the manual commands in sections 5 and 6.

---

## 8. Demo credentials

### Student

```text
Email: student@gsmcoe.ac.in
Password: student123
```

### Administrator

```text
Email: admin@gsmcoe.ac.in
Password: admin123
```

These are demonstration credentials only.

---

## 9. Hackathon demonstration flow

### Student flow

1. Open `http://localhost:5500`.
2. Sign in using the student account.
3. Review the populated dashboard.
4. Click **Report New Issue**.
5. Enter:

   ```text
   There is water leaking from the ceiling in classroom C204.
   ```

6. Select:
   - Location: `C Wing`
   - Floor: `2`
   - Room: `C204`
   - Severity: `High`

7. Click **Analyze & Submit Complaint**.
8. CampusCare analyzes the complaint locally.
9. Expected result:
   - Category: Plumbing
   - Department: Facilities
   - Priority: High
   - Hazard: No
   - Analysis source: Local Smart Analysis
10. The complaint is saved to the database.
11. The complaint details page opens automatically.
12. Review the complaint ID, metadata, keywords, priority, duplicate result, and timeline.

### Admin flow

1. Log out.
2. Log in using:

   ```text
   admin@gsmcoe.ac.in
   admin123
   ```

3. Review the admin dashboard.
4. Find the new complaint in the complaint list.
5. Open it.
6. Change the status from `Open` to `In Progress`.
7. Click **Update status**.
8. The status change is stored and a notification is created for the student.
9. Open the Campus Map.
10. Refresh the map if necessary.
11. Locate the marker in C Wing.
12. Click the marker to view complaint details.
13. Switch to **Campus Blueprint** to show the supplied floor-plan image.

---

## 10. Complaint analysis

### Local analysis

Local analysis is always available. It does not require an AI API key.

The backend checks the complaint text for keyword groups:

| Category | Example keywords | Department |
|---|---|---|
| Plumbing | water, leak, pipe, tap, drain, dripping | Facilities |
| Electrical | fan, light, bulb, wiring, power, socket, spark | Electrical Maintenance |
| IT / Network | wifi, internet, network, router, LAN, projector | IT Department |
| Sanitation | toilet, washroom, sewage, clogged, bathroom | Sanitation |
| Cleaning | garbage, dustbin, waste, trash, dirty, litter | Housekeeping |
| Infrastructure | wall, ceiling, door, window, chair, furniture, floor | Maintenance |
| Safety | fire, smoke, danger, unsafe, injury, accident, hazard, shock | Security / Safety |
| Canteen | food, kitchen, meal, water cooler, food quality | Canteen Management |
| Parking | parking, vehicle, bike, car, two wheeler | Security / Parking Management |

The result includes:

- Category
- Department
- Priority
- Hazard flag
- Extracted keywords
- Analysis source

Dangerous words can increase priority to `Critical`, even if the selected severity is lower.

Example:

```text
There is electric sparking near the laboratory.
```

Expected:

```text
Category: Electrical or Safety
Priority: Critical
Hazard: Yes
```

### Optional AI analysis

AI support is optional. The backend reads configuration from environment variables.

Copy the example file:

```bash
cd backend
cp .env.example .env
```

Windows users can copy the file manually.

Example configuration:

```env
AI_API_URL=https://api.openai.com/v1/chat/completions
AI_API_KEY=
AI_MODEL=gpt-4o-mini
AI_TIMEOUT=10
```

When `AI_API_KEY` is configured, the backend may attempt an OpenAI-compatible request. If the request fails, returns invalid JSON, times out, or is unavailable, the complaint automatically uses local analysis instead.

The frontend never contains a permanent API key.

Do not commit `.env` or real keys to source control.

---

## 11. Duplicate detection

CampusCare uses a lightweight similarity check rather than a vector database or embedding service.

The backend:

1. Normalizes the new complaint.
2. Extracts meaningful words.
3. Compares the description, location, and room with unresolved complaints.
4. Calculates token overlap similarity.
5. Stores the related complaint ID and similarity score when the threshold is reached.
6. Still saves the new complaint instead of rejecting it.

This supports a useful hackathon demonstration:

```text
Possible duplicate: Yes
Similarity: 78%
Related complaint: #101
```

The threshold can be configured with:

```env
DUPLICATE_THRESHOLD=0.42
```

---

## 12. Complaint status lifecycle

The current status values are:

```text
open
in_progress
resolved
```

The UI displays them as:

```text
Open
In Progress
Resolved
```

The details page shows a visual lifecycle timeline:

```text
Submitted → Open → In Progress → Resolved
```

Every administrator status update creates a record in the status history table and creates a student notification.

---

## 13. Campus map

The map page has two views.

### Interactive Issue Map

- Uses Leaflet.js.
- Uses OpenStreetMap tiles.
- Retrieves complaints from `/api/map/issues`.
- Uses fixed demonstration coordinates.
- Does not use GPS or browser geolocation.
- Shows unresolved complaints as active issues.
- Uses marker colors based on priority:
  - Critical/High: red
  - Medium: orange/yellow
  - Low: green
- Hazard markers have additional visual emphasis.
- Clicking an active issue focuses its marker.

### Campus Blueprint

- Uses the supplied `frontend/assets/campus-map.png` image.
- Keeps the original campus floor-plan concept.
- Does not replace the blueprint with a generic map.

If OpenStreetMap tiles are unavailable, the blueprint view remains available.

---

## 14. API endpoints

All application endpoints are prefixed with `/api`.

### Health

```http
GET /api/health
```

### Authentication

```http
POST /api/auth/login
GET  /api/auth/me
```

Login request:

```json
{
  "email": "student@gsmcoe.ac.in",
  "password": "student123"
}
```

The response contains a prototype bearer token and user information.

### Complaints

```http
GET   /api/complaints
POST  /api/complaints
GET   /api/complaints/{id}
PATCH /api/complaints/{id}/status
GET   /api/complaints/{id}/history
PATCH /api/complaints/{id}/department
```

Create complaint request:

```json
{
  "description": "There is water leaking from the ceiling in classroom C204.",
  "location": "C Wing",
  "floor": "2",
  "room": "C204",
  "severity": "high"
}
```

Status update request:

```json
{
  "status": "in_progress"
}
```

### Admin and analytics

```http
GET /api/admin/dashboard
GET /api/dashboard/analytics
GET /api/departments
```

### Map

```http
GET /api/map/issues
```

### Notifications

```http
GET   /api/notifications
PATCH /api/notifications/{id}/read
```

### Optional analysis

```http
POST /api/ai/analyze
```

---

## 15. Database tables

The current SQLite database contains the following application tables:

### users

Stores student and administrator accounts.

### complaints

Stores complaint text, location, classification, priority, hazard result, duplicate result, status, coordinates, and timestamps.

### complaint_status_history

Stores every administrator status change.

### notifications

Stores student notifications generated by status and department changes.

The database is generated by SQLAlchemy when the backend starts.

---

## 16. Environment variables

Example file: `backend/.env.example`

```env
DATABASE_URL=sqlite:///./campuscare.db
AI_API_URL=https://api.openai.com/v1/chat/completions
AI_API_KEY=
AI_MODEL=gpt-4o-mini
AI_TIMEOUT=10
DUPLICATE_THRESHOLD=0.42
FRONTEND_ORIGINS=http://localhost:5500,http://127.0.0.1:5500
```

### Variable descriptions

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLAlchemy database URL |
| `AI_API_URL` | OpenAI-compatible chat completion endpoint |
| `AI_API_KEY` | Optional server-side AI key |
| `AI_MODEL` | AI model name |
| `AI_TIMEOUT` | Maximum AI request time in seconds |
| `DUPLICATE_THRESHOLD` | Similarity threshold for possible duplicates |
| `FRONTEND_ORIGINS` | Allowed development frontend origins |

---

## 17. Troubleshooting

### “Failed to fetch” during login

Make sure both servers are running.

Backend:

```bash
cd CampusCare/backend
uvicorn main:app --reload --port 8000
```

Frontend:

```bash
cd CampusCare/frontend
python server.py
```

Open the frontend through:

```text
http://localhost:5500
```

Do not open `index.html` directly using `file://`.

### Port 8000 is already in use

Stop the existing process or use another backend port:

```bash
uvicorn main:app --reload --port 8001
```

Then run the frontend proxy with:

```bash
PORT=5501 BACKEND_URL=http://127.0.0.1:8001 python server.py
```

### Port 5500 is already in use

Use another frontend port:

```bash
PORT=5501 python server.py
```

### Database needs to be reset

Stop the backend, delete:

```text
backend/campuscare.db
```

Start the backend again. A fresh database and seed data will be created.

Do not delete the database while the server is running.

### Map tiles are blank

The interactive map uses OpenStreetMap tiles and therefore needs browser internet access. The campus blueprint view does not depend on map tiles.

### AI does not activate

This is expected when `AI_API_KEY` is empty or invalid. CampusCare should continue using Local Smart Analysis.

### Login says invalid credentials

Use the exact demo credentials:

```text
Student: student@gsmcoe.ac.in / student123
Admin: admin@gsmcoe.ac.in / admin123
```

### Browser shows an old version

Perform a hard refresh:

- Windows/Linux: `Ctrl + Shift + R`
- macOS: `Cmd + Shift + R`

---

## 18. Prototype limitations

This is a hackathon prototype, not a production deployment.

- Authentication uses a simple prototype token mechanism.
- Demo passwords are stored for local demonstration purposes.
- SQLite is used instead of MySQL for easy setup.
- Map coordinates are fixed demonstration coordinates.
- No GPS, live tracking, route navigation, or geolocation is used.
- The AI integration is optional and depends on provider configuration.
- Image attachments are not persisted in the current lightweight version.
- Leaflet/OpenStreetMap tiles require internet access.
- Department staff and complex permission hierarchies are not implemented.

These choices keep the project simple, stable, and easy to demonstrate.

---

## 19. Hackathon presentation summary

CampusCare demonstrates the complete flow:

```text
Student notices a problem
        ↓
Student submits a natural-language complaint
        ↓
Local Smart Analysis identifies category and department
        ↓
Priority and hazard are calculated
        ↓
Possible duplicates are detected
        ↓
Complaint is stored in SQLite
        ↓
Admin reviews it
        ↓
Admin updates status
        ↓
Student receives an updated status notification
        ↓
The complaint appears on the campus issue map
```

The main message of the product is:

> CampusCare does not only collect complaints. It turns unstructured student feedback into prioritized, department-routed, trackable campus action.

---

## 20. Second-pass engineering additions

The current build also includes a moderate second-pass backend upgrade while preserving the lightweight architecture:

- `backend/schema.sql` documents the relational schema used by SQLAlchemy.
- `backend/tests/test_analysis.py` covers water classification, hazard escalation, and duplicate similarity.
- `GET /api/dashboard/student` provides student summary metrics.
- `GET /api/map/buildings` provides building-level active, critical, and prevalence-ready map summaries.
- `GET /api/map/floors` provides supported floor choices for future blueprint overlays.
- `GET /api/ai/status` reports whether a server-side AI key is configured.
- `POST /api/ai/test` checks the current optional AI configuration state.
- `GET /api/complaints/{id}/history` returns complaint lifecycle history.
- `GET /api/notifications` and `PATCH /api/notifications/{id}/read` support database-backed notifications.
- `PATCH /api/complaints/{id}/department` supports admin department reassignment.
- `GET /api/dashboard/analytics` returns grouped status, priority, category, and department data.
- Complaint records include `duplicate_group_id` and `prevalence_count` for repeated-issue grouping.

Run backend tests with:

```bash
cd backend
pytest -q
```

The tests are intentionally small and deterministic so the project remains easy to run during a hackathon.

### Analysis layers

The active complaint workflow is:

```text
Local smart analysis
        ↓
Optional server-side AI attempt when AI_API_KEY exists
        ↓
Validate response
        ↓
Use AI result if valid
        ↓
Otherwise retain Local Smart Analysis
```

The current UI always presents the active analysis source honestly. No API key is shipped in frontend JavaScript.

### Prevalence model

When an unresolved complaint is similar above `DUPLICATE_THRESHOLD`, the new complaint is still saved, but it is linked to the related complaint group. The group prevalence count increases and may raise a medium issue to high operational priority after repeated reports. This provides a simple demonstration of the SIH prevalence concept without requiring embeddings or a vector database.

For a future PostgreSQL/pgvector deployment, the same complaint fields can be migrated to proper foreign keys, embedding columns, and a separate duplicate-match table. SQLite remains the default because it is the most reliable local hackathon configuration.
