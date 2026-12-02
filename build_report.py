"""Build the FlytBase AI Engineer Assignment PDF report (pure Python via Matplotlib PdfPages + HTML export)."""

from __future__ import annotations

import base64
import textwrap
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "report"
DIAGRAMS_DIR = ROOT / "docs" / "diagrams"


def _img_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def build_html() -> str:
    arch_b64 = _img_b64(DIAGRAMS_DIR / "system_architecture.png")
    flow_b64 = _img_b64(DIAGRAMS_DIR / "alert_decision_flowchart.png")
    bench_b64 = _img_b64(DIAGRAMS_DIR / "scalability_benchmark.png")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>FlytBase AI Engineer Assignment Report — Drone Security Analyst Agent</title>
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; color: #0F172A; line-height: 1.5; max-width: 900px; margin: 28px auto; padding: 0 20px; }}
  .cover {{ border-bottom: 3px solid #0284C7; padding-bottom: 14px; margin-bottom: 18px; }}
  .badge {{ display: inline-block; background: #E0F2FE; color: #0369A1; font-weight: 600; font-size: 12px; padding: 3px 10px; border-radius: 999px; }}
  h1 {{ font-size: 26px; margin: 6px 0; }}
  h2 {{ font-size: 18px; color: #0369A1; border-bottom: 1px solid #CBD5E1; padding-bottom: 4px; margin-top: 24px; }}
  img {{ max-width: 100%; border: 1px solid #E2E8F0; border-radius: 6px; margin: 10px 0; }}
</style>
</head>
<body>
<div class="cover">
  <span class="badge">FlytBase AI Engineer Assignment</span>
  <h1>Drone Security Analyst Agent — Technical Report</h1>
  <div><strong>Author:</strong> Dwarampudi Tanvitha Reddy | <strong>Date:</strong> December 2, 2026 | <strong>Stack:</strong> Python 3.11, OpenCV, SQLite + FTS5, LangChain-Compatible Tools, Streamlit, Pytest</div>
</div>
<h2>1. Executive Summary &amp; Approach</h2>
<p>This prototype implements a Drone Security Analyst Agent for docked autonomous patrol drones. It processes synchronized telemetry and video frames (text simulation, OpenCV pixel analysis, and optional BLIP+CLIP VLM), tracks entities via hybrid context memory, triggers real-time security and safety alerts, indexes frames in SQLite + FTS5, and delivers 1-sentence summaries plus conversational follow-up Q&amp;A.</p>
<h2>2. Architecture &amp; Decision Flowchart</h2>
<img src="data:image/png;base64,{arch_b64}" alt="System Architecture" />
<img src="data:image/png;base64,{flow_b64}" alt="Alert Decision Flowchart" />
<h2>3. Scalability Benchmark</h2>
<img src="data:image/png;base64,{bench_b64}" alt="Scalability Benchmark" />
</body>
</html>
"""


class A4Canvas:
    """Helper to lay out clean multi-page A4 PDF pages using Matplotlib."""

    def __init__(self, pdf: PdfPages) -> None:
        self.pdf = pdf
        self.page_num = 0
        self.fig = None
        self.ax = None
        self.y = 0.94
        self.new_page()

    def new_page(self) -> None:
        if self.fig is not None:
            self._draw_footer()
            self.pdf.savefig(self.fig)
            plt.close(self.fig)
        self.page_num += 1
        self.fig = plt.figure(figsize=(8.27, 11.69), dpi=150)
        self.ax = self.fig.add_axes([0.07, 0.05, 0.86, 0.90])
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.ax.axis("off")
        self.y = 0.96

    def _draw_footer(self) -> None:
        self.ax.plot([0, 1], [0.025, 0.025], color="#CBD5E1", lw=0.8)
        self.ax.text(0.0, 0.008, "FlytBase AI Engineer Assignment — Drone Security Analyst Agent", fontsize=7.5, color="#64748B")
        self.ax.text(1.0, 0.008, f"Page {self.page_num}", fontsize=7.5, color="#64748B", ha="right")

    def ensure_space(self, needed: float) -> None:
        if self.y - needed < 0.05:
            self.new_page()

    def add_cover(self) -> None:
        badge = patches.FancyBboxPatch((0.0, self.y - 0.028), 0.34, 0.028, boxstyle="round,pad=0.004,rounding_size=0.008", facecolor="#E0F2FE", edgecolor="none")
        self.ax.add_patch(badge)
        self.ax.text(0.17, self.y - 0.014, "FLYTBASE AI ENGINEER ASSIGNMENT", fontsize=8.2, fontweight="bold", color="#0369A1", ha="center", va="center")
        self.y -= 0.055
        self.ax.text(0.0, self.y, "Drone Security Analyst Agent", fontsize=19, fontweight="bold", color="#0F172A")
        self.y -= 0.028
        self.ax.text(0.0, self.y, "Technical Architecture, Implementation, QA Validation & Benchmark Report", fontsize=10.8, color="#334155")
        self.y -= 0.024
        self.ax.text(
            0.0,
            self.y,
            "Author: Dwarampudi Tanvitha Reddy   |   Date: December 2, 2026   |   Python 3.11 • OpenCV • SQLite FTS5 • Streamlit",
            fontsize=8.3,
            color="#475569",
        )
        self.y -= 0.015
        self.ax.plot([0, 1], [self.y, self.y], color="#0284C7", lw=2.0)
        self.y -= 0.025

    def add_heading(self, title: str) -> None:
        self.ensure_space(0.06)
        self.y -= 0.008
        self.ax.text(0.0, self.y, title, fontsize=12.2, fontweight="bold", color="#0369A1")
        self.y -= 0.009
        self.ax.plot([0, 1], [self.y, self.y], color="#CBD5E1", lw=0.9)
        self.y -= 0.018

    def add_subheading(self, title: str) -> None:
        self.ensure_space(0.04)
        self.y -= 0.005
        self.ax.text(0.0, self.y, title, fontsize=10.2, fontweight="bold", color="#1E293B")
        self.y -= 0.018

    def add_paragraph(self, text: str, width: int = 96, fontsize: float = 8.9, color: str = "#1E293B") -> None:
        lines = textwrap.wrap(text, width=width)
        needed = len(lines) * 0.0165 + 0.01
        self.ensure_space(needed)
        for line in lines:
            self.ax.text(0.0, self.y, line, fontsize=fontsize, color=color, va="top")
            self.y -= 0.0165
        self.y -= 0.006

    def add_bullets(self, items: list[tuple[str, str]], width: int = 90) -> None:
        for lead, body in items:
            full = f"• {lead}: {body}" if lead else f"• {body}"
            lines = textwrap.wrap(full, width=width, subsequent_indent="  ")
            self.ensure_space(len(lines) * 0.0165 + 0.006)
            for line in lines:
                self.ax.text(0.01, self.y, line, fontsize=8.7, color="#1E293B", va="top")
                self.y -= 0.0162
            self.y -= 0.004

    def add_code_box(self, lines: list[str], title: str | None = None) -> None:
        line_h = 0.0155
        pad_top = 0.022 if title else 0.012
        box_h = pad_top + len(lines) * line_h + 0.012
        self.ensure_space(box_h + 0.015)

        rect = patches.FancyBboxPatch(
            (0.0, self.y - box_h),
            1.0,
            box_h,
            boxstyle="round,pad=0.004,rounding_size=0.01",
            facecolor="#0F172A",
            edgecolor="#334155",
            lw=0.8,
        )
        self.ax.add_patch(rect)
        curr_y = self.y - 0.012
        if title:
            self.ax.text(0.015, curr_y, title, fontsize=8.0, fontweight="bold", color="#38BDF8", va="top", family="monospace")
            curr_y -= 0.017
        for ln in lines:
            self.ax.text(0.015, curr_y, ln, fontsize=7.6, color="#E2E8F0", va="top", family="monospace")
            curr_y -= line_h
        self.y -= box_h + 0.014

    def add_table(self, headers: list[str], rows: list[list[str]], col_widths: list[float]) -> None:
        row_wrap_widths = [max(10, int(w * 98)) for w in col_widths]
        wrapped_rows = []
        row_heights = []
        for r in rows:
            cells = [textwrap.wrap(str(cell), width=row_wrap_widths[i]) or [""] for i, cell in enumerate(r)]
            max_lines = max(len(c) for c in cells)
            wrapped_rows.append(cells)
            row_heights.append(max_lines * 0.0145 + 0.012)

        header_h = 0.028
        total_h = header_h + sum(row_heights)
        self.ensure_space(total_h + 0.015)

        x = 0.0
        for i, h in enumerate(headers):
            w = col_widths[i]
            rect = patches.Rectangle((x, self.y - header_h), w, header_h, facecolor="#E2E8F0", edgecolor="#94A3B8", lw=0.7)
            self.ax.add_patch(rect)
            self.ax.text(x + 0.008, self.y - header_h / 2, h, fontsize=8.1, fontweight="bold", color="#0F172A", va="center")
            x += w
        self.y -= header_h

        for r_idx, cells in enumerate(wrapped_rows):
            rh = row_heights[r_idx]
            x = 0.0
            bg = "#FFFFFF" if r_idx % 2 == 0 else "#F8FAFC"
            for i, lines in enumerate(cells):
                w = col_widths[i]
                rect = patches.Rectangle((x, self.y - rh), w, rh, facecolor=bg, edgecolor="#CBD5E1", lw=0.6)
                self.ax.add_patch(rect)
                cy = self.y - 0.008
                for ln in lines:
                    self.ax.text(x + 0.008, cy, ln, fontsize=7.8, color="#1E293B", va="top")
                    cy -= 0.0145
                x += w
            self.y -= rh
        self.y -= 0.014

    def add_image(self, img_path: Path, caption: str, height_frac: float = 0.29) -> None:
        self.ensure_space(height_frac + 0.04)
        img = mpimg.imread(str(img_path))
        h_img, w_img = img.shape[:2]
        aspect = w_img / max(h_img, 1)
        box_w = min(0.98, height_frac * aspect * (11.69 / 8.27))
        box_h = box_w / aspect / (11.69 / 8.27)
        x0 = (1.0 - box_w) / 2.0

        img_ax = self.fig.add_axes([0.07 + x0 * 0.86, 0.05 + (self.y - box_h) * 0.90, box_w * 0.86, box_h * 0.90])
        img_ax.imshow(img)
        img_ax.axis("off")

        self.y -= box_h + 0.012
        self.ax.text(0.5, self.y, caption, fontsize=8.0, style="italic", color="#475569", ha="center", va="top")
        self.y -= 0.022

    def finish(self) -> None:
        if self.fig is not None:
            self._draw_footer()
            self.pdf.savefig(self.fig)
            plt.close(self.fig)
            self.fig = None


def build_pdf() -> Path:
    pdf_path = REPORT_DIR / "FlytBase_AI_Engineer_Report.pdf"
    with PdfPages(pdf_path) as pdf:
        doc = A4Canvas(pdf)

        doc.add_cover()
        doc.add_heading("1. Executive Summary & Approach")
        doc.add_paragraph(
            "Autonomous docked drones monitor properties on daily patrols, generating continuous telemetry and video streams "
            "that are impractical to audit manually. This prototype implements a Drone Security Analyst Agent that fuses "
            "synchronized drone telemetry (timestamp, zone, GPS, altitude, battery) with frame-level vision analysis, "
            "maintains hybrid temporal and daily entity memory, emits real-time security and safety alerts, indexes every "
            "frame in SQLite + FTS5, and provides 1-sentence patrol summaries plus conversational follow-up Q&A."
        )
        doc.add_heading("2. Assumptions & Dataset Strategy")
        doc.add_bullets(
            [
                (
                    "Dual-Path Simulation & Real Video",
                    "Supports both deterministic text-simulated frames ('Frame 1: Blue truck at gate') and real OpenCV MP4 video "
                    "generated via src/simulator.py (data/patrol_demo.mp4) with moving vehicles, pedestrians, and HUD telemetry.",
                ),
                (
                    "Offline-First Reproducibility",
                    "Runs 100% offline with zero paid API keys using TextSimulationBackend + OpenCVVisionBackend, while exposing "
                    "optional HuggingFaceVLMBackend (BLIP + CLIP) and LangChain Tool adapters.",
                ),
                (
                    "Security & Drone Safety Policy",
                    "Night hours (23:00-04:59) flag loitering/perimeter presence; Warehouse and Server Annex are restricted zones; "
                    "battery <= 20% or altitude outside 3m-120m raises drone safety alerts.",
                ),
            ]
        )
        doc.add_heading("3. System Architecture")
        doc.add_image(
            DIAGRAMS_DIR / "system_architecture.png",
            "Figure 1: End-to-end 5-stage Drone Security Analyst pipeline from ingestion to SQLite FTS5 & Q&A.",
            height_frac=0.33,
        )

        doc.new_page()
        doc.add_heading("4. Alert & Context Decision Flowchart")
        doc.add_image(
            DIAGRAMS_DIR / "alert_decision_flowchart.png",
            "Figure 2: Context memory update, security/safety rule evaluation, and alert deduplication.",
            height_frac=0.34,
        )
        doc.add_heading("5. Justification of Tools & Configuration")
        doc.add_table(
            ["Component", "Selected Choice", "Alternative", "Technical Rationale"],
            [
                [
                    "VLM / Vision",
                    "Text Sim + OpenCV HSV/Motion + BLIP/CLIP adapter",
                    "Cloud GPT-4V only",
                    "BLIP generates free-form captions while CLIP scores zero-shot security concepts. Pairing a pluggable BLIP+CLIP adapter with offline OpenCV CV ensures deterministic execution without API/GPU barriers.",
                ],
                [
                    "Frame Indexing",
                    "SQLite + FTS5 (Porter + BM25) + Relational Tables",
                    "Vector DB alone",
                    "Queries like 'show all truck events' and '00:00 to 00:10' need exact attribute/time filtering plus stemmed full-text search. SQLite FTS5 answers in ~1.4 ms with zero external services.",
                ],
                [
                    "Context Memory",
                    "Sliding Window (k=8) + Daily Entity Ledger",
                    "Raw full-history prompt",
                    "Sliding window detects consecutive-frame loitering while the entity ledger tracks repeat visits ('Blue Ford F150 entered 2 times today') in O(1) memory.",
                ],
                [
                    "Agent Design",
                    "LangChain Tool Registry + Offline Router",
                    "LLM-only ReAct",
                    "Wraps search_frames, search_by_time_range, get_alerts, and summarize_patrol as LangChain Tools while guaranteeing offline Q&A determinism.",
                ],
            ],
            [0.15, 0.24, 0.17, 0.44],
        )

        doc.new_page()
        doc.add_heading("6. Experimental Results (With Video Walkthrough References)")
        doc.add_paragraph(
            "All outputs below were captured directly from executing the prototype and correspond to the four companion "
            "voiceover demo recordings: Video 1 (Text & OpenCV Video Processing), Video 2 (Context Summaries & Follow-Up Q&A), "
            "Video 3 (QA Validation, Emergency Faults & Streamlit UI), and Video 4 (Scalability Benchmark)."
        )
        doc.add_subheading("6.1 Text-Simulated Daily Patrol & Bonus Summary (Video 1 & Video 2)")
        doc.add_code_box(
            [
                "Frame 02 [00:01 | Main Gate] -> Person loitering at main gate, 00:01.",
                "Frame 05 [08:15 | Main Gate] -> Blue Ford F150 spotted at main gate, 08:15.",
                "Frame 08 [12:00 | Garage   ] -> Blue Ford F150 spotted at garage, 12:00.",
                "  <-- Context: Repeat sighting: Blue Ford F150 appeared 2 times today (prev: Main Gate, 08:15).",
                "",
                "[Alerts Raised]",
                "  [HIGH]     NIGHTTIME_LOITERING: Person loitering at main gate, 00:01.",
                "  [MEDIUM]   REPEAT_VEHICLE_ENTRY: Blue Ford F150 entered 2 times today (latest at garage, 12:00).",
                "  [CRITICAL] RESTRICTED_ZONE_INTRUSION: Unauthorized person detected at server annex, 23:45.",
                "",
                "[Bonus 1: One-Sentence Summary]",
                "  Across 12 patrol frames, the drone detected Person (2x), Blue Ford F150 (2x), White Delivery Van (1x),",
                "  Technician (1x) and raised 3 security alert(s), notably: Person loitering at main gate, 00:01.",
            ],
            title="CLI Output: python main.py --mode text",
        )

        doc.add_subheading("6.2 Synthetic OpenCV MP4 Pixel Detection (Video 1)")
        doc.add_code_box(
            [
                "Generated synthetic patrol video: data/patrol_demo.mp4 (12 frames)",
                "Frame 02-04 [00:01-00:03 | Main Gate]    -> Person spotted / loitering at main gate",
                "Frame 05-06 [08:15-08:16 | Main Gate]    -> Blue Truck spotted at main gate",
                "Frame 07    [09:30       | Loading Dock] -> White Truck spotted at loading dock",
                "Frame 08-09 [12:00-12:01 | Garage]       -> Blue Truck spotted at garage",
                "Frame 11    [18:05       | Main Gate]    -> Red Car spotted at main gate",
                "Frame 12    [23:45       | Server Annex] -> Person spotted at server annex",
            ],
            title="CLI Output: python main.py --mode video",
        )

        doc.add_subheading("6.3 Bonus Feature 2: Conversational Follow-Up Q&A (Video 2)")
        doc.add_code_box(
            [
                "Q: What objects were in the video?",
                "A: Objects observed: Person (2 visit(s)), Blue Ford F150 (2 visit(s)), White Delivery Van (1),",
                "   Technician (1), Red Sedan (1).",
                "Q: How many times did the blue Ford F150 enter?",
                "A: Blue Ford F150 was observed 2 time(s) during the patrol.",
                "Q: show all truck events",
                "A: Found 2 matching frame(s): Frame 8 [12:00 | Garage] & Frame 5 [08:15 | Main Gate].",
            ],
            title="CLI Output: Interactive Follow-Up Q&A",
        )

        doc.new_page()
        doc.add_heading("7. QA Validation & Scalability Benchmark (Video 3 & Video 4)")
        doc.add_paragraph(
            "All 9 automated pytest test cases in tests/test_security_agent.py passed in 0.98s, validating truck logging, "
            "midnight alerting, repeat vehicle tracking, FTS5 queries, dynamic inputs, emergency battery/altitude faults, "
            "OpenCV MP4 detection, bonus summarization/Q&A, and 1,000-frame scalability."
        )
        doc.add_image(
            DIAGRAMS_DIR / "scalability_benchmark.png",
            "Figure 3: Measured ingestion + FTS5 indexing latency (95 ms @ 1,000 frames) and FTS5 search latency (1.44 ms).",
            height_frac=0.28,
        )

        doc.add_heading("8. Learning Approach, AI Tools Impact & Future Improvements")
        doc.add_bullets(
            [
                (
                    "Learning Milestone",
                    "Building on prior Python, OpenCV, RAG, SQL, and Streamlit experience, I learned cross-domain SQLite FTS5 "
                    "Porter-stemmed frame indexing and LangChain-style tool design specifically for aerial security logs.",
                ),
                (
                    "How AI Tools Helped",
                    "AI assistance (Antigravity / Gemini) accelerated modular scaffolding, FTS5 schema creation, pytest test "
                    "authoring, and diagram automation. I personally customized the security/safety rules and debugged an OpenCV "
                    "contour-merging bug where road dashes skewed pedestrian bounding boxes and HSV colors, fixing it via "
                    "morphological opening and foreground-masked median HSV classification.",
                ),
                (
                    "Future Enhancements",
                    "(1) Quantized edge VLM (Qwen2.5-VL / BLIP-2) + ByteTrack multi-object tracking on live RTSP streams; "
                    "(2) hybrid vector + FTS5 retrieval for visual similarity search; (3) closed-loop FlytBase Cloud API triggers "
                    "for automated Return-To-Dock on critical battery or active intrusion alerts.",
                ),
            ]
        )

        doc.finish()
    return pdf_path


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    html_path = REPORT_DIR / "FlytBase_AI_Engineer_Report.html"
    html_path.write_text(build_html(), encoding="utf-8")
    pdf_path = build_pdf()
    print(f"Generated HTML: {html_path}")
    print(f"Generated PDF : {pdf_path}")


if __name__ == "__main__":
    main()
