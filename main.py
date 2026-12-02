"""CLI entry point for the FlytBase Drone Security Analyst Agent."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from src.agent import DroneSecurityAgent
from src.simulator import (
    generate_synthetic_patrol_video,
    get_emergency_scenario,
    get_scalability_scenario,
    get_standard_patrol_scenario,
)


def print_header(title: str) -> None:
    print("\n" + "=" * 72)
    print(f"  {title}")
    print("=" * 72)


def run_text_patrol(agent: DroneSecurityAgent) -> None:
    print_header("1. STANDARD TEXT-SIMULATED PATROL")
    frames = get_standard_patrol_scenario()
    summary = agent.process_stream(frames)

    print("\n[Canonical Event Logs]")
    for obs in agent.observations:
        notes = f"  <-- Context: {'; '.join(obs.context_notes)}" if obs.context_notes else ""
        print(f"  Frame {obs.frame_number:02d} [{obs.telemetry.timestamp} | {obs.telemetry.zone:<15}] -> {obs.log_entry}{notes}")

    print("\n[Real-Time Security Alerts]")
    for alert in agent.alerts:
        print(f"  [{alert.severity}] {alert.rule_name}: {alert.message}")
        print(f"      Recommendation: {alert.recommendation}")

    print("\n[Bonus 1: One-Sentence Video Summary]")
    print(f"  {summary.one_sentence_summary}")

    print("\n[Bonus 2: Follow-Up Q&A Examples]")
    sample_questions = [
        "show all truck events",
        "What objects were in the video?",
        "How many times did the blue Ford F150 enter?",
        "Were there any alerts at midnight?",
    ]
    for q in sample_questions:
        print(f"\n  Q: {q}")
        print(f"  A: {agent.answer_question(q)}")


def run_video_patrol(agent: DroneSecurityAgent, video_path: str = "data/patrol_demo.mp4") -> None:
    print_header("2. SYNTHETIC OPENCV VIDEO PATROL (PIXEL + CV DETECTION)")
    mp4_path, telemetry_list = generate_synthetic_patrol_video(video_path)
    print(f"  Generated synthetic patrol video: {mp4_path} ({len(telemetry_list)} frames)")

    summary = agent.process_video_file(mp4_path, telemetry_list, patrol_id="PATROL-VIDEO-01")
    for obs in agent.observations:
        print(f"  Frame {obs.frame_number:02d} [{obs.telemetry.timestamp} | {obs.telemetry.zone:<15}] -> {obs.log_entry}")

    print(f"\n  Alerts Raised: {summary.total_alerts}")
    for a in agent.alerts:
        print(f"  [{a.severity}] {a.message}")
    print(f"  1-Sentence Summary: {summary.one_sentence_summary}")


def run_emergency(agent: DroneSecurityAgent) -> None:
    print_header("3. EMERGENCY INTRUSION & DRONE SAFETY SCENARIO")
    frames = get_emergency_scenario()
    summary = agent.process_stream(frames)
    for obs in agent.observations:
        print(f"  Frame {obs.frame_number:02d} [{obs.telemetry.timestamp} | ALT {obs.telemetry.altitude_m}m | BAT {obs.telemetry.battery_pct}%] -> {obs.log_entry}")
    print("\n[Critical & High Alerts]")
    for a in agent.alerts:
        print(f"  [{a.severity}] {a.rule_name}: {a.message} -> {a.recommendation}")
    print(f"\n  Summary: {summary.one_sentence_summary}")


def run_scalability(agent: DroneSecurityAgent, num_frames: int) -> None:
    print_header(f"4. SCALABILITY BENCHMARK ({num_frames} FRAMES)")
    frames = get_scalability_scenario(num_frames=num_frames)
    t0 = time.perf_counter()
    summary = agent.process_stream(frames)
    elapsed = time.perf_counter() - t0

    q0 = time.perf_counter()
    hits = agent.indexer.search_frames("truck", patrol_id=summary.patrol_id, limit=5000)
    q_ms = (time.perf_counter() - q0) * 1000.0

    print(f"  Processed & indexed {summary.total_frames} frames in {elapsed:.3f}s ({summary.total_frames / max(elapsed, 1e-6):.1f} frames/sec)")
    print(f"  FTS5 query 'truck' returned {len(hits)} matching frames in {q_ms:.2f} ms")


def interactive_qa(agent: DroneSecurityAgent) -> None:
    print_header("INTERACTIVE FOLLOW-UP Q&A (type 'exit' to quit)")
    while True:
        try:
            q = input("\nAsk Security Agent > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q or q.lower() in ("exit", "quit"):
            break
        print(agent.answer_question(q))


def main() -> None:
    parser = argparse.ArgumentParser(description="FlytBase Drone Security Analyst Agent CLI")
    parser.add_argument(
        "--mode",
        choices=["text", "video", "emergency", "scale", "all"],
        default="all",
        help="Execution scenario mode",
    )
    parser.add_argument("--frames", type=int, default=1000, help="Frame count for scalability mode")
    parser.add_argument("--db", type=str, default="data/drone_index.db", help="SQLite index database path")
    parser.add_argument("--query", type=str, default=None, help="Run a one-shot follow-up query after processing")
    parser.add_argument("--interactive", action="store_true", help="Enter interactive Q&A shell after running")
    args = parser.parse_args()

    Path(args.db).parent.mkdir(parents=True, exist_ok=True)
    agent = DroneSecurityAgent(db_path=args.db, vision_mode="auto")

    try:
        if args.mode in ("text", "all"):
            run_text_patrol(agent)
        if args.mode in ("video", "all"):
            run_video_patrol(agent)
        if args.mode in ("emergency", "all"):
            run_emergency(agent)
        if args.mode in ("scale", "all"):
            run_scalability(agent, args.frames)

        if args.query:
            print_header(f"QUERY: {args.query}")
            print(agent.answer_question(args.query))

        if args.interactive:
            interactive_qa(agent)
    finally:
        agent.close()


if __name__ == "__main__":
    main()
