#!/usr/bin/env python3
"""
Example 05: Audio Kill Sound Notifier
Description:
    Plays a custom sound or audio chime in your headphones
    whenever you get a kill in Hunt: Showdown, PUBG, etc.
"""
import sys
import os
import winsound

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from openhighlights import HighlightsServer

server = HighlightsServer()

# Optional path to a custom .wav sound file (e.g., Quake "Headshot!" or bell chime)
CUSTOM_WAV_FILE = None

@server.on_highlight
def on_highlight(event):
    print(f"\n🎯 [KILL] {event.highlight_id} in {event.game_name}!")
    try:
        if CUSTOM_WAV_FILE and os.path.exists(CUSTOM_WAV_FILE):
            winsound.PlaySound(CUSTOM_WAV_FILE, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            # High-pitch victory beep
            winsound.Beep(1200, 200)
            winsound.Beep(1800, 250)
    except Exception as e:
        print(f"[-] Sound error: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("  Audio Kill Sound Notifier")
    print("  Plays audio feedback in your headphones on frags!")
    print("=" * 60)
    server.start()
