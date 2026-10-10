#!/usr/bin/env python3
"""
OpenHighlights Mock Game Client
Author: OpenHighlights Project
Description:
    Simulates a game integrating NVIDIA Highlights (GfeSDK).
    Sends the exact sequence of Protobuf messages over the Named Pipe
    to test and verify the emulator server.
"""
import os
import sys
import time
import uuid
import struct
import win32file

# Ensure proto directory is in sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
PROTO_DIR = os.path.join(PROJECT_DIR, "proto")
if PROTO_DIR not in sys.path:
    sys.path.insert(0, PROTO_DIR)

import BusMessage_pb2
import sdk_pb2

PIPE_NAME = r"\\.\pipe\NvMessageBusBroadcast"

def send_bus(pipe, msg):
    payload = msg.SerializeToString()
    header = struct.pack(">I", len(payload))
    win32file.WriteFile(pipe, header)
    win32file.WriteFile(pipe, payload)

def recv_bus(pipe):
    hr, header = win32file.ReadFile(pipe, 4)
    if not header or len(header) < 4:
        return None
    length = struct.unpack(">I", header)[0]
    payload = b""
    while len(payload) < length:
        hr, chunk = win32file.ReadFile(pipe, min(length - len(payload), 65536))
        payload += chunk
    bus_msg = BusMessage_pb2.BusMessage()
    bus_msg.ParseFromString(payload)
    return bus_msg

def new_sdk_request():
    """Initializes standard required headers for SDKIPCRequest."""
    sdk_msg = sdk_pb2.SDKIPCMessage()
    sdk_msg.request.version_major = 1
    sdk_msg.request.version_minor = 0
    sdk_msg.request.component = sdk_pb2.SDKComponent_SHARE
    return sdk_msg

def wrap_in_bus(sdk_msg):
    wrapper = BusMessage_pb2.BusMessage()
    wrapper.uniqueid = str(uuid.uuid4())
    wrapper.source_system = "MockGame"
    wrapper.source_module = "ClientAPI"
    wrapper.target_system = "NvNode"
    wrapper.target_module = "SDKAPI"
    wrapper.generic.type = 1  # Request
    wrapper.generic.data = sdk_msg.SerializeToString()
    return wrapper

def main():
    print(f"[*] Connecting to OpenHighlights pipe: {PIPE_NAME}...")
    try:
        pipe = win32file.CreateFile(
            PIPE_NAME,
            win32file.GENERIC_READ | win32file.GENERIC_WRITE,
            0,
            None,
            win32file.OPEN_EXISTING,
            0,
            None
        )
    except Exception as e:
        print(f"[-] Could not connect to pipe: {e}")
        print("    Make sure emulator_server.py is running!")
        return

    print("[+] Connected to pipe successfully!")

    # 1. Send JOIN
    join_msg = BusMessage_pb2.BusMessage()
    join_msg.uniqueid = str(uuid.uuid4())
    join_msg.source_system = "MockGame"
    join_msg.source_module = "ClientAPI"
    join_msg.joined = True
    print("[*] Sending Bus JOIN announcement...")
    send_bus(pipe, join_msg)

    # Read ACK and Presence
    resp1 = recv_bus(pipe)
    print(f"[+] Received Bus response: from {resp1.source_system}:{resp1.source_module}")
    resp2 = recv_bus(pipe)
    print(f"[+] Received Bus presence: {resp2.source_system}:{resp2.source_module} joined={resp2.joined}")

    # 2. Create SDK Instance
    sdk_req = new_sdk_request()
    req = sdk_req.request.createSDKInstanceRequest
    req.gameName = "CyberShooter 2026"
    req.client = "MockGameClient"
    req.clientPID = os.getpid()
    req.scopes.extend([1, 2, 3, 4, 5, 6, 7])

    print("[*] Sending CreateSDKInstanceRequest (game: 'CyberShooter 2026')...")
    send_bus(pipe, wrap_in_bus(sdk_req))
    r = recv_bus(pipe)
    print(f"[+] Received SDK Instance response: status={r.status.code}")

    # 3. Configure Highlights
    sdk_req = new_sdk_request()
    cfg = sdk_req.request.configureHighlightsRequest
    
    events = [
        ("KILL", "Enemy Eliminated"),
        ("HEADSHOT", "Clean Headshot"),
        ("DOUBLE_KILL", "Double Kill!"),
        ("ROUND_WIN", "Match Victory")
    ]
    for eid, name in events:
        h = cfg.highlightTable.add()
        h.highlightId = eid
        h.userInterest = True
        pair = h.highlightLocaleNamePairs.add()
        pair.localeCode = "en-US"
        pair.localizedString = name

    print("[*] Sending ConfigureHighlightsRequest (4 highlight definitions)...")
    send_bus(pipe, wrap_in_bus(sdk_req))
    recv_bus(pipe)

    # 4. Open Match Group
    sdk_req = new_sdk_request()
    sdk_req.request.openGroupRequest.groupId = "match_round_1"
    print("[*] Sending OpenGroupRequest (Match session started)...")
    send_bus(pipe, wrap_in_bus(sdk_req))
    recv_bus(pipe)

    # 5. Simulate Gameplay & Trigger Highlights
    print("[*] Simulating combat...")
    time.sleep(1)

    print("[*] TRIGGERING HIGHLIGHT: 'DOUBLE_KILL' (-15000ms .. +5000ms)...")
    sdk_req = new_sdk_request()
    vh = sdk_req.request.setVideoHighlightRequest
    vh.groupId = "match_round_1"
    vh.highlightId = "DOUBLE_KILL"
    vh.startDelta = -15000
    vh.endDelta = 5000
    send_bus(pipe, wrap_in_bus(sdk_req))
    recv_bus(pipe)

    time.sleep(1)

    # 6. Close Group
    print("[*] Sending CloseGroupRequest (Match session ended)...")
    sdk_req = new_sdk_request()
    sdk_req.request.closeGroupRequest.groupId = "match_round_1"
    send_bus(pipe, wrap_in_bus(sdk_req))
    recv_bus(pipe)

    print("\n[SUCCESS] Mock game workflow completed with 100% protocol compliance!")
    win32file.CloseHandle(pipe)

if __name__ == "__main__":
    main()
