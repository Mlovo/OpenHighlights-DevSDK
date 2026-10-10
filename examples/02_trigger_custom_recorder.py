#!/usr/bin/env python3
"""
Example 02: Custom Recorder Hook
Description:
    Demonstrates how a gamer can hook their own recording software,
    custom script, or video editing marker logger when a kill happens.
"""
import sys
import os
import time
import subprocess

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from openhighlights import HighlightsServer

server = HighlightsServer()

# Path to your custom recording script, batch file, or executable
CUSTOM_RECORDER_CMD = None  # e.g., ["python", "save_clip.py"] or "ffmpeg ..."
MARKERS_FILE = "match_combat_markers.txt"

@server.on_highlight
def save_highlight_clip(event):
    print(f"\n[TRIGGER] Event '{event.highlight_id}' fired in {event.game_name}!")

    # 1. Log combat marker for video editing (DaVinci Resolve / Premiere Pro)
    timestamp_str = time.strftime("%H:%M:%S")
    with open(MARKERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp_str}] {event.game_name} - {event.highlight_id} (Window: {event.start_delta_ms}ms..{event.end_delta_ms}ms)\n")
    print(f"  [+] Marker saved to {MARKERS_FILE}")

    # 2. Trigger your custom recorder if configured
    if CUSTOM_RECORDER_CMD:
        print(f"  [*] Executing recorder command: {CUSTOM_RECORDER_CMD}")
        try:
            subprocess.run(CUSTOM_RECORDER_CMD, check=True)
            print("  [+] Custom clip recorder executed successfully!")
        except Exception as e:
            print(f"  [-] Recorder command failed: {e}")
    else:
        print("  [TIP] You can put your own recording command, FFmpeg trigger, or OBS signal here!")

if __name__ == "__main__":
    print("=" * 60)
    print("  Custom Recorder Hook Template")
    print("  Listens for kills and executes your recording logic.")
    print("=" * 60)
    server.start()
