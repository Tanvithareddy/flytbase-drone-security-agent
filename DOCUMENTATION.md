# Drone Security Analyst Agent — Complete Documentation & Technical Report

**Author:** Dwarampudi Tanvitha Reddy  
**Assignment:** FlytBase AI Engineer Assignment  
**Repository:** `https://github.com/Tanvithareddy/flytbase-drone-security-agent`  
**Stack:** Python 3.11 • OpenCV • SQLite + FTS5 • LangChain-Compatible Tools • Streamlit • Pytest

---

## Table of Contents
1. [Feature Specification & Value to Property Owners](#1-feature-specification--value-to-property-owners)
2. [System Architecture & Design Artifacts](#2-system-architecture--design-artifacts)
3. [Assumptions, Tools & Technical Justifications](#3-assumptions-tools--technical-justifications)
4. [Experimental Results & Bonus Features](#4-experimental-results--bonus-features)
5. [QA Testing & Scalability Benchmarks](#5-qa-testing--scalability-benchmarks)
6. [Setup & Execution Instructions](#6-setup--execution-instructions)
7. [Learning Reflection & AI Tools Workflow Impact](#7-learning-reflection--ai-tools-workflow-impact)
8. [Future Improvements](#8-future-improvements)

---

## 1. Feature Specification & Value to Property Owners

Autonomous docked drones perform scheduled daily perimeter patrols over residential estates, warehouses, and commercial campuses. Raw video streams and flight telemetry overwhelm human operators—requiring manual review of hours of footage after an incident occurs.

The **Drone Security Analyst Agent** transforms passive patrol feeds into an active, searchable security intelligence system:
1. **Reduces operator fatigue** by converting raw video + telemetry into structured logs (e.g., `"Blue Ford F150 spotted at garage, 12:00."`).
2. **Prevents security blind spots in real time** by evaluating contextual rules (nighttime loitering, repeat vehicle entries, restricted-zone intrusions, drone safety faults) and raising prioritized alerts (e.g., `"Person loitering at main gate, 00:01."`).
3. **Enables instant forensic recall** via frame-by-frame indexing (`SQLite + FTS5`) and conversational follow-up Q&A (`"show all truck events"`, `"What objects were in the video?"`).

### Key Functional Requirements
- **Requirement 1 — Multimodal Telemetry & Video Ingestion (`src/simulator.py`, `src/vlm_processor.py`)**: Synchronizes drone telemetry (`timestamp`, `zone`, `lat`, `lon`, `altitude_m`, `battery_pct`, `patrol_id`) with both deterministic text-simulated frames and real OpenCV `.mp4` video frames (plus optional BLIP + CLIP VLM weights).
- **Requirement 2 — Context Memory & Real-Time Alerting (`src/context_manager.py`, `src/alert_engine.py`)**: Tracks consecutive-frame loitering via a bounded sliding window and tracks daily repeat appearances via an entity ledger, evaluating security & drone-safety rules with cooldown deduplication.
- **Requirement 3 — Cross-Domain Frame Indexing & Analyst Agent (`src/indexer.py`, `src/agent.py`)**: Persists every frame, detection, and alert in SQLite + FTS5 (`porter unicode61`, BM25 ranking) and exposes LangChain-compatible tools for **1-sentence summarization** and **follow-up Q&A**.

---

## 2. System Architecture & Design Artifacts

### 2.1 End-to-End 5-Stage Pipeline
![System Architecture](docs/diagrams/system_architecture.png)

```mermaid
flowchart LR
    A["Telemetry Stream\n(Time, Zone, GPS, Alt, Battery)"] --> C["Frame-Telemetry\nSynchronizer"]
    B["Video Feed / Text Frames\n(MP4 / OpenCV / Text Sim)"] --> C
    C --> D["VLM / CV Perception\n(Text / OpenCV / BLIP+CLIP)"]
    D --> E["Context & Episodic Memory\n(Sliding Window + Entity Ledger)"]
    E --> F["Rule-Based Alert Engine\n(Loitering, Repeat Entry, Safety)"]
    E --> G["SQLite + FTS5\nFrame-by-Frame Index"]
    F --> G
    G --> H["Security Analyst Agent\n(Summarizer + Follow-up Q&A)"]
    F --> I["Real-Time Alerts & CLI / Streamlit UI"]
    H --> I
```

### 2.2 Context & Alert Decision Flowchart
![Alert Decision Flowchart](docs/diagrams/alert_decision_flowchart.png)

### 2.3 Cross-Domain Database Schema (`SQLite + FTS5`)
```mermaid
erDiagram
    PATROLS ||--o{ FRAMES : contains
    FRAMES ||--o{ DETECTIONS : has
    FRAMES ||--o{ ALERTS : triggers

    PATROLS {
        string patrol_id PK
        string drone_id
        string started_at
        string summary
    }
    FRAMES {
        int id PK
        string patrol_id FK
        int frame_number
        string timestamp
        string zone
        float altitude_m
        float battery_pct
        float lat
        float lon
        string caption
        string log_entry
        string backend_used
    }
    DETECTIONS {
        int id PK
        int frame_id FK
        string patrol_id
        string object_type
        string color
        string label
        string activity
        float confidence
    }
    ALERTS {
        int id PK
        string patrol_id FK
        int frame_number
        string timestamp
        string zone
        string severity
        string rule_name
        string message
        string recommendation
    }
```

---

## 3. Assumptions, Tools & Technical Justifications

### Assumptions & Dataset Strategy
- **Dual-Path Dataset**: Built (a) a 12-frame text-simulated daily patrol covering midnight loitering and repeat vehicle entries (`Blue Ford F150` at `08:15` and `12:00`), (b) an OpenCV-rendered synthetic MP4 (`data/patrol_demo.mp4`) with moving actors and HUD overlay, (c) a 4-frame emergency fault scenario, and (d) a 1,000–2,000 frame scalability generator.
- **Security & Drone Safety Policy**: `23:00–04:59` is treated as sensitive night hours; `Warehouse` and `Server Annex` are restricted zones; battery `<= 20%` triggers `CRITICAL` Return-To-Dock; altitude outside `3.0m–120.0m` triggers `HIGH` altitude anomaly.

### Justification of Tools & Configurations
| Component | Selected Choice | Alternative Evaluated | Rationale |
| :--- | :--- | :--- | :--- |
| **VLM / Vision** | Text Sim + OpenCV HSV/Motion + BLIP/CLIP adapter | Cloud GPT-4V only | **BLIP** generates free-form captions while **CLIP** scores zero-shot security attributes. Pairing a pluggable BLIP+CLIP adapter with offline OpenCV CV ensures 100% offline reproducibility without API/GPU barriers. |
| **Frame Indexing** | SQLite + **FTS5** (`porter unicode61`, BM25) + Relational Tables | Vector DB (FAISS / Chroma) alone | Security queries like `"show all truck events"`, `"Blue Ford F150"`, and `"00:00 to 00:10"` require deterministic attribute/timestamp filtering + stemmed full-text search (~1.44 ms at 1,000 frames). |
| **Context Memory** | Sliding Window (`k=8`) + Daily Entity Ledger | Raw full-history prompt | Sliding window detects frame-to-frame loitering while the entity ledger tracks cross-hour recurrences (*"Blue Ford F150 entered 2 times today"*) in O(1) memory. |
| **Agent Design** | LangChain-Compatible `Tool` Registry + Offline Router | LLM-only ReAct loop | Exposes `search_frames`, `search_by_time_range`, `get_alerts`, `get_entity_counts`, and `summarize_patrol` as LangChain `Tool` wrappers with deterministic offline Q&A. |

---

## 4. Experimental Results & Bonus Features

> Corresponding demo recordings (with voiceover): **Video 1** (Text & OpenCV Video Processing), **Video 2** (Context Summaries & Follow-Up Q&A), **Video 3** (QA Suite, Emergency Faults & Streamlit Dashboard), **Video 4** (Scalability Benchmark).

### 4.1 Text-Simulated Daily Patrol (`python main.py --mode text`)
```text
Frame 02 [00:01 | Main Gate] -> Person loitering at main gate, 00:01.
Frame 05 [08:15 | Main Gate] -> Blue Ford F150 spotted at main gate, 08:15.
Frame 08 [12:00 | Garage   ] -> Blue Ford F150 spotted at garage, 12:00.
  <-- Context: Repeat sighting: Blue Ford F150 appeared 2 times today (previous at Main Gate, 08:15).

[Real-Time Security Alerts]
  [HIGH]     NIGHTTIME_LOITERING: Person loitering at main gate, 00:01.
  [MEDIUM]   REPEAT_VEHICLE_ENTRY: Blue Ford F150 entered 2 times today (latest at garage, 12:00).
  [CRITICAL] RESTRICTED_ZONE_INTRUSION: Unauthorized person detected at server annex, 23:45.

[Bonus 1: One-Sentence Video Summary]
  Across 12 patrol frames, the drone detected Person (2x), Blue Ford F150 (2x), White Delivery Van (1x), Technician (1x) and raised 3 security alert(s), notably: Person loitering at main gate, 00:01.
```

### 4.2 Synthetic OpenCV MP4 Video Analysis (`python main.py --mode video`)
```text
Generated synthetic patrol video: data\patrol_demo.mp4 (12 frames)
Frame 02-04 [00:01-00:03 | Main Gate]    -> Person spotted / loitering at main gate
Frame 05-06 [08:15-08:16 | Main Gate]    -> Blue Truck spotted at main gate
Frame 07    [09:30       | Loading Dock] -> White Truck spotted at loading dock
Frame 08-09 [12:00-12:01 | Garage]       -> Blue Truck spotted at garage
Frame 11    [18:05       | Main Gate]    -> Red Car spotted at main gate
Frame 12    [23:45       | Server Annex] -> Person spotted at server annex
```

### 4.3 Bonus Feature 2: Conversational Follow-Up Q&A (`--interactive`)
```text
Q: What objects were in the video?
A: Objects observed during the patrol: Person (2 visit(s)), Blue Ford F150 (2 visit(s)), White Delivery Van (1 visit(s)), Technician (1 visit(s)), Red Sedan (1 visit(s)).

Q: How many times did the blue Ford F150 enter?
A: Blue Ford F150 was observed 2 time(s) during the patrol.

Q: show all truck events
A: Found 2 matching frame(s):
- Frame 8 [12:00 | Garage]: Blue Ford F150 spotted at garage, 12:00.
- Frame 5 [08:15 | Main Gate]: Blue Ford F150 spotted at main gate, 08:15.
```

---

## 5. QA Testing & Scalability Benchmarks

### 5.1 Automated Pytest Suite (`tests/test_security_agent.py`)
Result: **9 passed in 0.77s** (`pytest -v`)

| Test Case | Scenario Covered | Verified Outcome | Status |
| :--- | :--- | :--- | :---: |
| `test_truck_logged_correctly` | `"Blue Ford F150 spotted at garage"` at `12:00` | Logged canonically & retrieved via `"show all truck events"` | PASSED |
| `test_alert_triggered_at_midnight` | `"Person loitering at main gate"` at `00:01` | Triggered `HIGH` `NIGHTTIME_LOITERING` alert | PASSED |
| `test_repeat_vehicle_entry_context` | Blue Ford F150 at `08:15` & `12:00` | Ledger tracked `2` visits & raised `REPEAT_VEHICLE_ENTRY` | PASSED |
| `test_frame_by_frame_index_queries` | 12-frame patrol in SQLite + FTS5 | 2 truck hits & 4 frames in `00:00–00:10` window | PASSED |
| `test_emergency_and_drone_safety_alerts` | Intrusion + `18%` battery + `125.5m`/`2.0m` altitude | Raised `RESTRICTED_ZONE_INTRUSION`, `DRONE_LOW_BATTERY`, `DRONE_ALTITUDE_ANOMALY`, `AFTER_HOURS_VEHICLE` | PASSED |
| `test_dynamic_custom_input` | Runtime custom telemetry & frame text | Flagged unseen after-hours vehicle & warehouse intrusion | PASSED |
| `test_synthetic_opencv_video_pipeline` | 12-frame MP4 analyzed pixel-by-pixel | Detected `Person`, `Blue Truck`, `White Truck`, `Red Car` & raised 3 alerts | PASSED |
| `test_bonus_summarization_and_followup_qa` | 1-sentence summary + follow-up Q&A | Answered inventory, frequency & midnight alert questions | PASSED |
| `test_scalability_1000_frames` | 1,000-frame ingestion & FTS5 query | Completed well under latency threshold | PASSED |

### 5.2 Scalability Benchmark Results
| Corpus Size (Frames) | Ingestion + FTS5 Indexing Latency (ms) | FTS5 `'truck'` Query Latency (ms) |
| :---: | :---: | :---: |
| 100 | 10.0 ms | 0.49 ms |
| 250 | 23.7 ms | 0.97 ms |
| 500 | 42.6 ms | 0.77 ms |
| 1,000 | 95.0 ms | 1.44 ms |
| 2,000 | 230.8 ms | 3.23 ms |

![Scalability Benchmark](docs/diagrams/scalability_benchmark.png)

---

## 6. Setup & Execution Instructions

```powershell
# 1. Create virtual environment & install dependencies
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Run automated QA suite
pytest -v

# 3. Run CLI suite (Text Patrol, Synthetic OpenCV MP4, Emergency, 1,000-Frame Benchmark)
python main.py --mode all

# 4. Run interactive follow-up Q&A shell
python main.py --mode text --interactive

# 5. Launch Streamlit Operator Dashboard
streamlit run app.py
```

---

## 7. Learning Reflection & AI Tools Workflow Impact

- **Learning Milestone**: Building on prior Python, OpenCV, RAG, SQL, and Streamlit experience, I learned cross-domain SQLite FTS5 Porter-stemmed frame indexing and LangChain-style tool design tailored for aerial security logs.
- **How AI Tools Helped**: AI coding assistance (Antigravity / Gemini) accelerated modular architecture scaffolding (`src/`), FTS5 schema creation, pytest authoring, and diagram/report automation. I customized the security and drone-safety rules and diagnosed/fixed an OpenCV contour-merging bug where road lane dashes merged with pedestrian silhouettes and skewed HSV color averages—resolving it via morphological opening and foreground-masked median HSV classification.

---

## 8. Future Improvements
1. **Edge VLM + Multi-Object Tracking**: Integrate quantized `Qwen2.5-VL` or `BLIP-2` with ByteTrack IDs on live RTSP drone streams.
2. **Hybrid Vector + FTS5 Search**: Combine CLIP visual embeddings with SQLite FTS5 metadata filters for visual similarity queries.
3. **Closed-Loop FlytBase Dock Integration**: Trigger automated Return-To-Dock or spotlight/orbit commands via FlytBase Cloud APIs upon `CRITICAL` alerts.
