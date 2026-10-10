#!/usr/bin/env python3
"""
Example 03: OBS Studio WebSocket Auto-Clipper
Description:
    Automatically saves the OBS Replay Buffer on kills without emulating
    any keyboard hotkeys (zero hunter crouching, zero key collisions).
Requirements:
    pip install obsws-python
"""
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from openhighlights import HighlightsServer

try:
    import obsws_python as obs
except ImportError:
    obs = None

OBS_HOST = "localhost"
OBS_PORT = 4455
OBS_PASSWORD = ""  # Set if you have password enabled in OBS WebSocket settings

server = HighlightsServer()

def get_obs_client():
    if not obs:
        return None
    try:
        return obs.ReqClient(host=OBS_HOST, port=OBS_PORT, password=OBS_PASSWORD, timeout=3)
    except Exception as e:
        print(f"[-] Could not connect to OBS WebSocket ({OBS_HOST}:{OBS_PORT}): {e}")
        return None

@server.on_highlight
def on_highlight(event):
    print(f"\n[EVENT] {event.game_name} -> {event.highlight_id}")
    client = get_obs_client()
    if client:
        try:
            # 7 second delay so the post-kill action is captured in the buffer
            print("  [*] Waiting 7 seconds for combat aftermath...")
            time.sleep(7.0)
            client.save_replay_buffer()
            print("  [+] OBS Replay Buffer saved successfully!")
        except Exception as e:
            print(f"  [-] Failed to save OBS buffer: {e}")
    else:
        print("  [!] Install 'pip install obsws-python' and enable WebSocket in OBS (Tools -> WebSocket Server Settings)")

if __name__ == "__main__":
    print("=" * 60)
    print("  OBS Studio WebSocket Auto-Clipper")
    print("  Saves replay buffer on kills with ZERO keyboard hotkeys!")
    print("=" * 60)
    server.start()
