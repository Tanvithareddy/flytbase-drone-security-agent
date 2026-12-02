# Drone Security Analyst Agent (FlytBase AI Engineer Assignment)

An autonomous **Drone Security Analyst Agent** prototype for a docked patrol drone monitoring a fixed property daily. It ingests synchronized telemetry and video frames (text-simulated, OpenCV MP4 video, or optional Hugging Face BLIP/CLIP VLM), maintains sliding-window + episodic context memory, raises real-time security and drone-safety alerts, indexes every frame in **SQLite + FTS5**, and supports **1-sentence patrol summarization** plus **conversational follow-up Q&A**.

---

## Project Structure

```text
flytbase-drone-security-agent/
├── app.py                          # Interactive Streamlit Operator Dashboard
├── main.py                         # CLI runner (text, video, emergency, scale, interactive Q&A)
├── pytest.ini                      # Pytest configuration
├── requirements.txt                # Python dependencies
├── src/
│   ├── models.py                   # TelemetryPacket, FrameInput, DetectedObject, SecurityAlert
│   ├── simulator.py                # Patrol scenarios + OpenCV synthetic MP4 video generator
│   ├── vlm_processor.py            # TextSimulationBackend, OpenCVVisionBackend, HuggingFaceVLMBackend
│   ├── context_manager.py          # Sliding window (loitering) + daily entity frequency ledger
│   ├── alert_engine.py             # Real-time security & drone-safety rule engine with cooldowns
│   ├── indexer.py                  # Cross-domain SQLite + FTS5 (BM25) frame-by-frame indexer
│   └── agent.py                    # DroneSecurityAgent (LangChain tools, summarizer, follow-up Q&A)
├── tests/
│   └── test_security_agent.py      # 9 automated QA, dynamic-input, CV, bonus, and scale tests
├── scripts/
│   └── generate_diagrams.py        # Generates architecture, flowchart, and benchmark PNGs
├── docs/
│   ├── FEATURE_SPEC.md             # Feature specification & property owner value
│   ├── ARCHITECTURE.md             # System design, Mermaid diagrams, and trade-offs
│   ├── TESTING.md                  # QA validation report & scalability benchmarks
│   ├── VIDEO_DEMO_SCRIPT.md        # Goal-by-goal screen recording & voiceover script
│   └── diagrams/                   # Generated PNG architecture, flowchart, and benchmark charts
└── report/
    ├── build_report.py             # Reproducible HTML -> PDF report generator
    └── FlytBase_AI_Engineer_Report.pdf
```

---

## Setup & Installation

### Prerequisites
- Python **3.10+** (verified on Python **3.11.3**)

### 1. Create a virtual environment & install dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

*(Optional)* To enable live Hugging Face VLM weights (`Salesforce/blip-image-captioning-base` + `openai/clip-vit-base-patch32`) or LangChain LLM routing:
```bash
pip install transformers torch langchain
```
> **Note:** The prototype runs **100% offline with zero API keys** out of the box using `TextSimulationBackend` and `OpenCVVisionBackend` (which extracts foreground silhouettes, HSV colors, and inter-frame motion directly from `.mp4` frames).

---

## How to Run

### 1. Run Full CLI Suite (Text Patrol + Synthetic OpenCV MP4 + Emergency + 1,000-Frame Benchmark)
```bash
python main.py --mode all
```

### 2. Run Individual Modes or Interactive Follow-Up Q&A
```bash
# Standard daily text patrol + interactive follow-up Q&A shell
python main.py --mode text --interactive

# Generate & analyze a real synthetic MP4 video with OpenCV
python main.py --mode video

# Emergency intrusion + critical battery/altitude safety test
python main.py --mode emergency

# One-shot FTS5 query after processing
python main.py --mode text --query "show all truck events"
```

### 3. Launch the Interactive Streamlit Dashboard
```bash
streamlit run app.py
```

### 4. Run Automated QA Tests
```bash
pytest -v
```

---

## Design Decisions & Architecture Choices

1. **Pluggable Perception Layer (`src/vlm_processor.py`)**:
   - **Why both Text Simulation, OpenCV CV, and BLIP+CLIP?** Relying solely on cloud APIs or 2GB+ Hugging Face weights makes offline grading brittle. By defining a clean `BaseVisionBackend` abstraction, `TextSimulationBackend` gives deterministic CI/QA testing, `OpenCVVisionBackend` processes real `.mp4` pixels via background subtraction + masked HSV median color classification + centroid motion tracking, and `HuggingFaceVLMBackend` provides a drop-in BLIP captioner + CLIP zero-shot classifier.
2. **Hybrid Context Management (`src/context_manager.py`)**:
   - **Sliding Window (`deque(maxlen=8)`)**: Detects temporal persistence (e.g., a person staying at `Main Gate` across consecutive frames is upgraded to `loitering`).
   - **Daily Entity Ledger**: Aggregates non-adjacent sightings across the entire 24-hour patrol without overflowing LLM context windows, catching cross-hour events like *"Blue Ford F150 entered 2 times today"*.
3. **Cross-Domain Frame-by-Frame Indexing (`src/indexer.py`)**:
   - **SQLite + FTS5 (`porter unicode61`)**: Every frame is indexed in normalized relational tables (`frames`, `detections`, `alerts`) plus an FTS5 inverted index (`frames_fts`). This supports sub-5ms BM25 keyword queries (`"show all truck events"`) and exact time-window filtering (`00:00`–`00:10`).
4. **Bonus Enhancements (`src/agent.py`)**:
   - **1-Sentence Video Summarizer**: Synthesizes total frames, top entity frequencies, and headline alert into an operator-ready single sentence.
   - **Follow-Up Q&A Agent**: Exposes LangChain-compatible `Tool` wrappers (`search_frames`, `search_by_time_range`, `get_alerts`, `get_entity_counts`, `summarize_patrol`) backed by deterministic tool routing so every answer cites exact frames and timestamps.

---

## AI Tools Used & Workflow Impact

- **AI Coding Assistant (Antigravity / Gemini)**: Accelerated architecture scaffolding, modular Python design (`src/`), OpenCV synthetic MP4 rendering + masked HSV color segmentation, SQLite FTS5 schema & Porter query normalization, `pytest` QA suite generation, and `matplotlib` diagram + PDF report automation.
- **Human Engineering & Validation**: Customized the security/drone-safety alert rules (`NIGHTTIME_LOITERING`, `REPEAT_VEHICLE_ENTRY`, `RESTRICTED_ZONE_INTRUSION`, `DRONE_LOW_BATTERY`, `DRONE_ALTITUDE_ANOMALY`), diagnosed and fixed OpenCV road-dash contour merging in `OpenCVVisionBackend` by switching to morphological opening + foreground-masked median HSV classification, and verified all 9 tests and 2,000-frame benchmarks locally.
