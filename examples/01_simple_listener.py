#!/usr/bin/env python3
"""
Example 01: Simple Highlight Event Listener
Description:
    Catches in-game kills, downeds, and deaths in real-time
    from Hunt: Showdown, PUBG, etc., and prints them in console.
"""
import sys
import os

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# Add src to python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from openhighlights import HighlightsServer

server = HighlightsServer()

kill_count = 0

@server.on_game_connected
def on_game(session):
    print(f"\n[+] Game detected: {session.game_name} (PID: {session.pid})", flush=True)
    print(f"[*] Supported highlight events: {session.registered_events}", flush=True)

@server.on_match_start
def on_start(game_name, group_id):
    global kill_count
    kill_count = 0
    print(f"\n[MATCH STARTED] Game: {game_name}, Session: {group_id}", flush=True)

@server.on_highlight
def on_highlight(event):
    global kill_count
    kill_count += 1
    print(f"\n[*] [FRAG #{kill_count}] Game: {event.game_name} | Event: {event.highlight_id}", flush=True)
    print(f"    Clip Window: {event.start_delta_ms}ms to {event.end_delta_ms}ms", flush=True)

@server.on_match_end
def on_end(game_name, group_id):
    print(f"\n[MATCH FINISHED] Total highlights captured: {kill_count}", flush=True)

if __name__ == "__main__":
    print("=" * 60, flush=True)
    print("  OpenHighlights - Live Gaming Event Listener", flush=True)
    print("  Launch Hunt: Showdown, PUBG, or run test_client.bat...", flush=True)
    print("=" * 60, flush=True)
    server.start()
