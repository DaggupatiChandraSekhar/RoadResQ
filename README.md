# RoadResQ – Smart Accident Detection and Emergency Response System

**Theme:** Emergency Care That Saves Crash Victims  
**Project:** Road Safety Innovation Challenge / Hackathon 2027

## 1. Project Overview

RoadResQ is a smartphone-based accident detection and emergency incident reporting prototype designed to help reduce delays in initiating assistance after road accidents.

Road accidents can leave victims unconscious, injured, or unable to contact emergency services. This becomes particularly concerning for solo travellers, two-wheeler riders, and people travelling through isolated roads.

RoadResQ addresses this problem by monitoring smartphone motion sensor readings, identifying unusual movement patterns that may indicate an accident, and providing an opportunity for the user to cancel a potential emergency alert.

If the user does not cancel the alert within the confirmation period, an incident is automatically registered in the system with available GPS coordinates and sensor information.

## 2. Problem Statement

Accident victims may be unable to report an accident themselves, especially when travelling alone or when seriously injured.

Delays in reporting incidents can affect how quickly assistance is initiated.

RoadResQ aims to provide an automated mechanism for identifying potential accident-like motion patterns and registering incidents without requiring the user to manually initiate every alert.

## 3. Proposed Solution

RoadResQ uses smartphone motion sensors and a rule-based detection mechanism to identify unusual movement patterns.

The system follows this workflow:

1. **Sensor Monitoring:** Collects accelerometer and gyroscope readings from a supported smartphone browser.
2. **Sensor Processing:** Processes incoming readings and calculates acceleration and angular velocity magnitudes.
3. **Accident Detection:** Evaluates sensor readings against configurable thresholds and checks for consecutive unusual events.
4. **Confirmation Countdown:** Displays a 15-second confirmation window when a potential accident is detected.
5. **User Cancellation:** Allows the user to cancel the alert if they are safe.
6. **Incident Registration:** If the countdown expires, the backend registers the incident.
7. **Location Tracking:** Attaches available GPS coordinates to the incident.
8. **Dashboard:** Displays registered incidents, timestamps, severity, and status.

## 4. Key Features

- Smartphone-based motion sensor monitoring.
- Rule-based potential accident detection.
- Accelerometer and gyroscope data processing.
- Consecutive unusual-event detection.
- 15-second accident confirmation countdown.
- User-controlled alert cancellation.
- Automatic incident registration.
- Manual emergency alert functionality.
- GPS-based incident location capture.
- SQLite-based incident storage.
- Duplicate incident suppression using a session-based cooldown.
- Dashboard for viewing registered incidents.
- REST API integration between frontend and backend.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Motion Sensors | DeviceMotion API |
| Location | Browser Geolocation API |
| Database | SQLite |
| Mapping | Leaflet and OpenStreetMap (dashboard map integration is optional/in progress) |
| Testing | Python unittest |
| Version Control | Git and GitHub |

## 6. System Architecture

RoadResQ follows a modular frontend-backend architecture.

**Frontend**
- Collects smartphone sensor readings.
- Requests location permissions.
- Sends sensor batches to the backend.
- Displays accident confirmation countdowns.
- Provides manual emergency alert functionality.
- Displays registered incidents on the dashboard.

**Detection Module**
- Validates sensor readings.
- Calculates acceleration and angular velocity magnitudes.
- Evaluates configurable detection thresholds.
- Identifies consecutive unusual sensor events.
- Returns detection results and sensor summaries.

**Backend**
- Provides Flask REST API endpoints.
- Processes sensor batches.
- Registers confirmed incidents.
- Prevents duplicate incident registration within the configured cooldown period.
- Retrieves incident records.
- Updates incident statuses.

**Database**
- Stores incident information.
- Maintains timestamps, GPS coordinates, severity, sensor information, and incident status.

## 7. Project Structure

```text
RoadResQ/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── backend/
│   ├── __init__.py
│   ├── database.py
│   ├── models.py
│   ├── routes.py
│   └── services.py
│
├── detection/
│   ├── __init__.py
│   ├── accident_detector.py
│   ├── sensor_processor.py
│   └── config.py
│
├── templates/
│   ├── index.html
│   ├── monitoring.html
│   └── dashboard.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── app.js
│       ├── sensors.js
│       ├── location.js
│       ├── alert.js
│       └── dashboard.js
│
├── database/
│
├── sample_data/
│   └── sensor_samples.csv
│
└── tests/
    ├── test_detector.py
    ├── test_api.py
    └── test_cooldown.py
```

## 8. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- A modern web browser.
- A smartphone with supported motion sensors for live sensor testing.

### Step 1: Clone the repository

```bash
git clone https://github.com/DaggupatiChandraSekhar/RoadResQ.git
```

### Step 2: Navigate to the project folder

```bash
cd RoadResQ
```

### Step 3: Create a virtual environment

Windows:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the application

```bash
python app.py
```

Open the application in your browser using the local address configured by the Flask application, typically:

```text
http://127.0.0.1:5000
```

For smartphone sensor and GPS testing, use a supported secure HTTPS connection or localhost where browser permissions permit it.

## 9. Running Tests

RoadResQ includes automated tests for accident detection, API functionality, and duplicate incident prevention.

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

The implemented test suite contains 21 tests:

- 10 accident detection tests.
- 6 API tests.
- 5 cooldown tests.

All 21 tests passed during the project's development testing.

The detection tests cover scenarios such as normal riding, sudden braking, phone drops, pothole impacts, simulated impacts, insufficient data, and invalid sensor readings.

## 10. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks backend availability. |
| POST | `/api/sensors/batch` | Processes incoming sensor readings. |
| POST | `/api/incidents/confirm` | Registers a confirmed potential accident. |
| POST | `/api/incidents` | Registers an incident. |
| GET | `/api/incidents` | Retrieves registered incidents. |
| PUT | `/api/incidents/<id>/status` | Updates incident status. |
| POST | `/api/alerts` | Registers a manual emergency alert. |

## 11. Detection Mechanism

RoadResQ currently uses a rule-based accident detection approach rather than a trained machine learning model.

The detection module evaluates:

- Acceleration magnitude.
- Angular velocity magnitude.
- Consecutive unusual sensor events.

The current prototype uses configurable thresholds:

- Acceleration threshold: 20.0 m/s².
- Angular velocity threshold: 3.0 rad/s.
- Minimum consecutive unusual events: 2.

A potential accident is identified when sufficiently unusual acceleration and rotational movement occur together for the required consecutive samples.

The detection module returns a risk level, reason, detected indicators, and sensor summary.

A confirmation countdown is then presented to the user before an incident is registered.

## 12. Limitations

RoadResQ is an experimental proof of concept and has the following limitations:

- Detection thresholds are rule-based and require further validation using real-world accident datasets.
- Synthetic sensor samples are used for controlled testing.
- Sudden braking, rough roads, phone drops, and other unusual movements may produce false positives.
- Browser-based sensor monitoring is dependent on device compatibility, permissions, and browser behaviour.
- Reliable background monitoring when the browser is closed or the phone is locked is not implemented.
- GPS availability and accuracy depend on the user's device and environment.
- The prototype does not directly dispatch ambulances or contact police services.
- The session-based duplicate prevention mechanism currently operates in application memory and resets when the backend restarts.

## 13. Future Improvements

Potential future development includes:

- Native Android application for reliable background sensor monitoring.
- Improved accident detection using validated real-world datasets.
- Machine learning-based classification after sufficient labelled data becomes available.
- Improved false-positive reduction.
- Emergency contact notification integration.
- Integration with authorized emergency response services.
- More advanced incident mapping and analytics.
- Cloud deployment and scalable incident management.

## 14. Project Impact

RoadResQ aims to improve the process of reporting potential road accidents, particularly in situations where victims may be unable to request help themselves.

By combining smartphone motion sensing, automated incident registration, and GPS-based location information, the prototype demonstrates a practical approach to reducing the delay between detecting a potential accident and recording an incident for further response.

## 15. Team Contributions

The project was developed collaboratively by a three-member team.

- **Detection Module:** Sensor processing, rule-based accident detection, and detection testing.
- **Backend Module:** Flask API development, incident management, database integration, and cooldown implementation.
- **Frontend Module:** User interface, sensor integration, monitoring interface, emergency alerts, and dashboard.

---

**RoadResQ – Smart Technology for Safer Roads.**