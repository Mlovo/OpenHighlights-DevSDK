#!/usr/bin/env python3
"""
Example 04: Discord Kill-Feed Notifier
Description:
    Sends live kill notifications and match results to your Discord server
    via Discord Webhook.
"""
import sys
import os
import json
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from openhighlights import HighlightsServer

# Paste your Discord Channel Webhook URL here
DISCORD_WEBHOOK_URL = ""

server = HighlightsServer()

def send_discord_message(content):
    if not DISCORD_WEBHOOK_URL:
        print(f"[Discord Preview] {content} (Set DISCORD_WEBHOOK_URL to send live)")
        return
    try:
        data = json.dumps({"content": content}).encode("utf-8")
        req = urllib.request.Request(
            DISCORD_WEBHOOK_URL,
            data=data,
            headers={"Content-Type": "application/json", "User-Agent": "OpenHighlights"}
        )
        urllib.request.urlopen(req, timeout=5)
        print("  [+] Sent to Discord!")
    except Exception as e:
        print(f"  [-] Discord webhook error: {e}")

@server.on_match_start
def on_start(game_name, group_id):
    send_discord_message(f"🎮 **{game_name}** match started! (`{group_id}`)")

@server.on_highlight
def on_highlight(event):
    send_discord_message(f"🎯 **{event.game_name}**: Scored **{event.highlight_id}**! 🔥")

@server.on_match_end
def on_end(game_name, group_id):
    send_discord_message(f"🏁 **{game_name}** match ended.")

if __name__ == "__main__":
    print("=" * 60)
    print("  Discord Live Kill-Feed Notifier")
    print("=" * 60)
    server.start()
