"""Interactive Streamlit Dashboard for the FlytBase Drone Security Analyst Agent."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.agent import DroneSecurityAgent
from src.models import FrameInput, TelemetryPacket
from src.simulator import (
    generate_synthetic_patrol_video,
    get_emergency_scenario,
    get_scalability_scenario,
    get_standard_patrol_scenario,
)


st.set_page_config(
    page_title="FlytBase Drone Security Analyst",
    page_icon="🛸",
    layout="wide",
)

st.title("Drone Security Analyst Agent")
st.caption("Autonomous Docked Drone Telemetry + Video Perception + Frame-by-Frame SQLite FTS5 Index + Follow-Up Q&A")


@st.cache_resource
def get_agent() -> DroneSecurityAgent:
    return DroneSecurityAgent(db_path="data/streamlit_index.db", vision_mode="auto")


agent = get_agent()

with st.sidebar:
    st.header("Patrol Control")
    scenario = st.selectbox(
        "Select Scenario",
        [
            "Standard Daily Patrol (Text Simulation)",
            "Synthetic MP4 Video Patrol (OpenCV CV)",
            "Emergency Intrusion & Low-Battery Fault",
            "Scalability Stress Test (1,000 Frames)",
            "Custom Dynamic Frame Input",
        ],
    )
    run_btn = st.button("Run Patrol Analysis", type="primary", use_container_width=True)

if "last_summary" not in st.session_state:
    summary = agent.process_stream(get_standard_patrol_scenario())
    st.session_state["last_summary"] = summary

if scenario == "Custom Dynamic Frame Input":
    st.subheader("Dynamic Input Builder")
    col1, col2, col3, col4 = st.columns(4)
    ts = col1.text_input("Timestamp (HH:MM)", value="00:01")
    zone = col2.selectbox("Zone", ["Main Gate", "Garage", "Warehouse", "Perimeter Fence", "Loading Dock", "Server Annex"])
    alt = col3.number_input("Altitude (m)", min_value=0.0, max_value=200.0, value=24.0)
    bat = col4.number_input("Battery (%)", min_value=0.0, max_value=100.0, value=92.0)
    desc = st.text_input("Simulated Frame Description", value="Blue Ford F150 entering main gate")
    if run_btn:
        custom_frame = FrameInput(
            frame_number=1,
            telemetry=TelemetryPacket(timestamp=ts, zone=zone, altitude_m=alt, battery_pct=bat, patrol_id="PATROL-CUSTOM"),
            text_description=desc,
            source_type="text",
        )
        st.session_state["last_summary"] = agent.process_stream([custom_frame])
elif run_btn:
    if scenario == "Standard Daily Patrol (Text Simulation)":
        st.session_state["last_summary"] = agent.process_stream(get_standard_patrol_scenario())
    elif scenario == "Synthetic MP4 Video Patrol (OpenCV CV)":
        mp4, tel = generate_synthetic_patrol_video("data/patrol_demo.mp4")
        st.session_state["last_summary"] = agent.process_video_file(mp4, tel, patrol_id="PATROL-VIDEO-01")
    elif scenario == "Emergency Intrusion & Low-Battery Fault":
        st.session_state["last_summary"] = agent.process_stream(get_emergency_scenario())
    elif scenario == "Scalability Stress Test (1,000 Frames)":
        st.session_state["last_summary"] = agent.process_stream(get_scalability_scenario(1000))

summary = st.session_state["last_summary"]

# KPI metrics row
k1, k2, k3, k4 = st.columns(4)
k1.metric("Patrol ID", summary.patrol_id)
k2.metric("Frames Indexed", summary.total_frames)
k3.metric("Objects Detected", summary.total_detections)
k4.metric("Security Alerts", summary.total_alerts)

st.info(f"**1-Sentence Patrol Summary:** {summary.one_sentence_summary}")

tab_logs, tab_alerts, tab_index, tab_qa = st.tabs(
    ["Event Logs & Telemetry", "Security Alerts", "Frame-by-Frame Index Search", "Follow-Up Q&A Agent"]
)

with tab_logs:
    rows = [
        {
            "Frame": o.frame_number,
            "Time": o.telemetry.timestamp,
            "Zone": o.telemetry.zone,
            "Alt (m)": o.telemetry.altitude_m,
            "Battery (%)": o.telemetry.battery_pct,
            "Canonical Log": o.log_entry,
            "Context Notes": "; ".join(o.context_notes) if o.context_notes else "-",
        }
        for o in agent.observations[:250]
    ]
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if not df.empty:
        c1, c2 = st.columns(2)
        c1.line_chart(df.set_index("Frame")["Battery (%)"])
        c2.line_chart(df.set_index("Frame")["Alt (m)"])

with tab_alerts:
    if not agent.alerts:
        st.success("No security or safety alerts triggered during this patrol.")
    else:
        for alert in agent.alerts:
            box = st.error if alert.severity in ("CRITICAL", "HIGH") else st.warning
            box(
                f"**[{alert.severity}] {alert.rule_name}** — {alert.message}\n\n"
                f"Frame `{alert.frame_number}` | Time `{alert.timestamp}` | Zone `{alert.zone}`  \n"
                f"**Recommended Action:** {alert.recommendation}"
            )

with tab_index:
    sc1, sc2, sc3 = st.columns([2, 1, 1])
    search_q = sc1.text_input("Full-Text Search (FTS5)", value="truck")
    t_start = sc2.text_input("Start Time", value="00:00")
    t_end = sc3.text_input("End Time", value="23:59")

    hits = agent.indexer.search_frames(search_q, patrol_id=summary.patrol_id) if search_q.strip() else []
    hits = [h for h in hits if t_start <= h["timestamp"] <= t_end]
    st.write(f"Matched **{len(hits)}** indexed frame(s):")
    if hits:
        st.dataframe(pd.DataFrame(hits), use_container_width=True, hide_index=True)

with tab_qa:
    st.write("Ask follow-up questions about objects, repeat entries, time windows, or alerts.")
    q_input = st.text_input("Question", value="What objects were in the video?")
    if st.button("Ask Analyst Agent"):
        st.markdown(agent.answer_question(q_input))
