# Ignis – Wildfire Early Warning & Readiness Network

Ignis is a human-centered wildfire readiness system that fuses satellite intelligence, local weather, vegetation dryness, topography, and community hazard reports into a single Ignition Index (IG Index). Each community receives personalized prevention guidance, adaptive alerts, and downloadable offline readiness bundles.

This repository contains:
- `backend/`: FastAPI service that powers data fusion, IG Index analytics, adaptive alerts, and offline mode generators.
- `chatbot/`: A lightweight Ignis Guide chatbot that translates risk insights into conversational guidance.

## Highlights
- **Satellite + Ground Fusion**: Pulls NASA FIRMS hotspots, weather forecasts, vegetation dryness, and slope/aspect context into a gridded danger model.
- **Community IG Index**: Every grid cell receives an IG Index (0–10) with explainable guidance tiers (Safe, Moderate, High, Extreme).
- **Crowd Prevention Network**: Residents and first responders can flag hazards that are cross-checked against satellite detections.
- **Offline Readiness**: Generates 48-hour offline packages with risk levels, instructions, and vibration-based alert triggers.
- **Adaptive Alerting**: Personalizes route, shelter, and guidance suggestions based on distance, user type, and accessibility needs.
- **Chatbot Interface**: Ignis Guide delivers live risk summaries, logs hazards, and prepares offline bundles via natural language.

## Quick Start
### 1. Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the API
```bash
uvicorn app:app --reload
```
The API will be available at `http://127.0.0.1:8000`. Interactive docs live at `/docs`.

### 3. Sample API Calls
- **Refresh a location** (fuses data + returns IG Index):
  ```bash
  curl -X POST http://127.0.0.1:8000/api/refresh \
       -H "Content-Type: application/json" \
       -d '{"latitude": 34.2, "longitude": -117.2}'
  ```
- **Submit a hazard report**:
  ```bash
  curl -X POST http://127.0.0.1:8000/api/hazards \
       -H "Content-Type: application/json" \
       -d '{"reporter_type": "volunteer", "description": "Power line arcing near ridge", "latitude": 34.21, "longitude": -117.18, "confidence": 0.7}'
  ```
- **Download offline readiness bundle**:
  ```bash
  curl http://127.0.0.1:8000/api/offline-bundle
  ```

All external data handlers fall back to synthetic samples when live APIs are unavailable, so the MVP runs reliably during hackathons or offline demos.

### 4. Use the Ignis Guide Chatbot
```bash
cd /workspace
python -m chatbot.chatbot
```
The demo conversation walks through risk status, hazard logging, and offline readiness downloads.

## Architecture Overview
```
backend/
├── app.py                      # FastAPI entrypoint
├── ignis/
│   ├── api/                    # REST schemas + routes
│   ├── config.py               # Environment configuration
│   ├── data/                   # NASA FIRMS, weather, vegetation, topography, and crowd connectors
│   ├── models/                 # Pydantic models for grid cells, alerts, and users
│   ├── services/
│   │   ├── coordinator.py      # Orchestrates ingestion, fusion, alerts, offline bundles
│   │   ├── ingestion.py        # Data fetching + normalization
│   │   ├── fusion.py           # Risk fusion and IG Index computation
│   │   ├── alerting.py         # Adaptive alert generation
│   │   ├── offline.py          # Offline package builder
│   │   └── verification.py     # AI-inspired false positive filter
│   ├── storage/                # In-memory repository for demo
│   └── utils/                  # Geo helpers
└── requirements.txt

chatbot/
├── chatbot.py                  # Ignis Guide conversational agent
└── prompts.py                  # System prompt & canned tips
```

## IG Index Scale & Guidance
| IG Index | Label    | Community Guidance                                              |
|----------|----------|-----------------------------------------------------------------|
| 0–3      | Safe     | Review go-bags, confirm contact trees, keep defensible space.   |
| 4–6      | Moderate | Remove debris, monitor advisories, prep outdoor hoses.          |
| 7–8      | High     | Harden homes, stage valuables, synchronize household plan.      |
| 9–10     | Extreme  | Execute evacuation plans, check neighbors, secure shelters.     |

## Hackathon Roadmap
| Phase | Focus | Deliverables |
|-------|-------|--------------|
| Phase 1 (MVP, 48h) | Fusion + Alerts | NASA FIRMS ingestion, weather blending, IG Index heatmap, sample alerts, chatbot demo. |
| Phase 2 | Community Loop | Live hazard intake, AI verification upgrades, offline map caching. |
| Phase 3 | Productionization | Swap in durable storage, integrate Push/SMS gateways, extend to additional satellites. |

## Extending Ignis
- **Swap data sources**: Update connectors in `ignis/data/` to point at authenticated feeds or GIS rasters.
- **Persist data**: Replace `InMemoryRepository` with PostgreSQL/PostGIS or Firebase.
- **Messaging**: Connect `AlertingService` to Twilio, OneSignal, or radio gateway devices.
- **Modeling**: Plug a trained classifier into `VerificationService` for more robust false positive filtering.

## License
MIT – use Ignis to help your community get ahead of the next wildfire.
