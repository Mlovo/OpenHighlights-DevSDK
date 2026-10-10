#!/usr/bin/env python3
"""
OpenHighlights - Easy Event Bus for Gamers & Tool Developers
Author: OpenHighlights Project
Description:
    Simple, high-level Python library to intercept in-game highlight events
    from games like Hunt: Showdown, PUBG, War Thunder, etc.
    Works on AMD, Intel, and NVIDIA GPUs without GeForce Experience.
"""
import os
import sys
import time
import uuid
import struct
import threading
from dataclasses import dataclass
from typing import Callable, List, Optional
import win32pipe
import win32file
import pywintypes

# Ensure proto directory is in sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
PROTO_DIR = os.path.join(PROJECT_DIR, "proto")
if PROTO_DIR not in sys.path:
    sys.path.insert(0, PROTO_DIR)

import BusMessage_pb2
import sdk_pb2

PIPE_NAME = r"\\.\pipe\NvMessageBusBroadcast"

@dataclass
class HighlightEvent:
    game_name: str
    highlight_id: str
    group_id: str
    start_delta_ms: int
    end_delta_ms: int
    timestamp: float

@dataclass
class GameSession:
    game_name: str
    pid: int
    registered_events: List[str]

class HighlightsServer:
    """
    A lightweight, zero-dependency server that intercepts in-game NVIDIA Highlights
    events and dispatches them to user-defined callbacks.
    """
    def __init__(self, pipe_name=PIPE_NAME):
        self.pipe_name = pipe_name
        self.running = False
        self._highlight_callbacks: List[Callable[[HighlightEvent], None]] = []
        self._game_connected_callbacks: List[Callable[[GameSession], None]] = []
        self._match_start_callbacks: List[Callable[[str, str], None]] = []
        self._match_end_callbacks: List[Callable[[str, str], None]] = []

    def on_highlight(self, func: Callable[[HighlightEvent], None]):
        """Decorator or method to register a highlight event callback."""
        self._highlight_callbacks.append(func)
        return func

    def on_game_connected(self, func: Callable[[GameSession], None]):
        """Callback fired when a game connects and announces its supported events."""
        self._game_connected_callbacks.append(func)
        return func

    def on_match_start(self, func: Callable[[str, str], None]):
        """Callback fired when a match session starts: func(game_name, group_id)."""
        self._match_start_callbacks.append(func)
        return func

    def on_match_end(self, func: Callable[[str, str], None]):
        """Callback fired when a match session ends: func(game_name, group_id)."""
        self._match_end_callbacks.append(func)
        return func

    def _send_bus_msg(self, pipe, msg):
        payload = msg.SerializeToString()
        header = struct.pack(">I", len(payload))
        win32file.WriteFile(pipe, header)
        win32file.WriteFile(pipe, payload)

    def _handle_client(self, pipe, client_id):
        game_name = "Unknown Game"
        game_pid = 0
        registered_events = []

        try:
            while self.running:
                hr, header = win32file.ReadFile(pipe, 4)
                if not header or len(header) < 4:
                    break
                length = struct.unpack(">I", header)[0]

                chunks = []
                bytes_left = length
                while bytes_left > 0:
                    hr, chunk = win32file.ReadFile(pipe, min(bytes_left, 65536))
                    if not chunk:
                        break
                    chunks.append(chunk)
                    bytes_left -= len(chunk)

                payload = b"".join(chunks)
                if len(payload) < length:
                    break

                bus_msg = BusMessage_pb2.BusMessage()
                bus_msg.ParseFromString(payload)

                if bus_msg.joined:
                    # Handshake ACK
                    join_reply = BusMessage_pb2.BusMessage()
                    join_reply.uniqueid = str(uuid.uuid4())
                    join_reply.reference_uniqueid = bus_msg.uniqueid
                    join_reply.source_system = "MessageBusBroadcast"
                    join_reply.source_module = "Broadcaster"
                    join_reply.target_system = bus_msg.source_system
                    join_reply.target_module = bus_msg.source_module
                    join_reply.status.code = BusMessage_pb2.BusMessage.Status.Completed
                    p = join_reply.bus_peer.add()
                    p.system = "NvNode"
                    p.module = "SDKAPI"
                    self._send_bus_msg(pipe, join_reply)

                    nv_join = BusMessage_pb2.BusMessage()
                    nv_join.uniqueid = str(uuid.uuid4())
                    nv_join.source_system = "NvNode"
                    nv_join.source_module = "SDKAPI"
                    nv_join.joined = True
                    self._send_bus_msg(pipe, nv_join)

                elif bus_msg.HasField("generic") and bus_msg.generic.data:
                    sdk_msg = sdk_pb2.SDKIPCMessage()
                    sdk_msg.ParseFromString(bus_msg.generic.data)
                    which = sdk_msg.WhichOneof("message")

                    if which == "request":
                        req = sdk_msg.request
                        req_type = req.WhichOneof("request")

                        resp_sdk = sdk_pb2.SDKIPCMessage()
                        resp_sdk.response.retval = 0
                        resp_sdk.response.retstatus = "SUCCESS"

                        if req_type == "createSDKInstanceRequest":
                            cr = req.createSDKInstanceRequest
                            game_name = cr.gameName or cr.client or "Unknown Game"
                            game_pid = cr.clientPID
                            inst_resp = resp_sdk.response.createSDKInstanceResponse
                            inst_resp.installedGfeVersion = "3.28.0.412"
                            inst_resp.installedGfeSDKIPCVersionMajor = 1
                            inst_resp.installedGfeSDKIPCVersionMinor = 0
                            for sc in (cr.scopes if cr.scopes else [1, 2, 3, 4, 5, 6, 7]):
                                sp = inst_resp.scopePermission.add()
                                sp.scope = sc
                                sp.permission = 1

                        elif req_type == "configureHighlightsRequest":
                            ch = req.configureHighlightsRequest
                            registered_events = [h.highlightId for h in ch.highlightTable]
                            session = GameSession(game_name=game_name, pid=game_pid, registered_events=registered_events)
                            for cb in self._game_connected_callbacks:
                                threading.Thread(target=cb, args=(session,), daemon=True).start()

                        elif req_type == "openGroupRequest":
                            og = req.openGroupRequest
                            for cb in self._match_start_callbacks:
                                threading.Thread(target=cb, args=(game_name, og.groupId), daemon=True).start()

                        elif req_type == "closeGroupRequest":
                            cg = req.closeGroupRequest
                            for cb in self._match_end_callbacks:
                                threading.Thread(target=cb, args=(game_name, cg.groupId), daemon=True).start()

                        elif req_type == "setVideoHighlightRequest":
                            vh = req.setVideoHighlightRequest
                            event = HighlightEvent(
                                game_name=game_name,
                                highlight_id=vh.highlightId,
                                group_id=vh.groupId,
                                start_delta_ms=vh.startDelta,
                                end_delta_ms=vh.endDelta,
                                timestamp=time.time()
                            )
                            for cb in self._highlight_callbacks:
                                threading.Thread(target=cb, args=(event,), daemon=True).start()

                        elif req_type == "getUserConfigRequest":
                            resp_sdk.response.getUserConfigResponse.gameEnabled = True

                        elif req_type == "getUILanguageRequest":
                            resp_sdk.response.getUILanguageResponse.localeName = "en-US"

                        elif req_type == "isClientAliveRequest":
                            resp_sdk.response.isClientAliveResponse.alive = True

                        # Send ACK
                        reply_bus = BusMessage_pb2.BusMessage()
                        reply_bus.uniqueid = str(uuid.uuid4())
                        reply_bus.reference_uniqueid = bus_msg.uniqueid
                        reply_bus.source_system = "NvNode"
                        reply_bus.source_module = "SDKAPI"
                        reply_bus.target_system = bus_msg.source_system
                        reply_bus.target_module = bus_msg.source_module
                        reply_bus.status.code = BusMessage_pb2.BusMessage.Status.Completed
                        reply_bus.generic.type = 2
                        reply_bus.generic.data = resp_sdk.SerializeToString()
                        self._send_bus_msg(pipe, reply_bus)

        except Exception as e:
            print(f"[OpenHighlights] Error: {e}", flush=True)
        finally:
            try:
                win32file.CloseHandle(pipe)
            except Exception:
                pass

    def start(self, block=True):
        """Starts the Highlights server. Set block=False to run in background."""
        self.running = True

        def server_loop():
            client_id = 0
            while self.running:
                try:
                    pipe = win32pipe.CreateNamedPipe(
                        self.pipe_name,
                        win32pipe.PIPE_ACCESS_DUPLEX,
                        win32pipe.PIPE_TYPE_BYTE | win32pipe.PIPE_READMODE_BYTE | win32pipe.PIPE_WAIT,
                        win32pipe.PIPE_UNLIMITED_INSTANCES,
                        65536,
                        65536,
                        0,
                        None
                    )
                    try:
                        win32pipe.ConnectNamedPipe(pipe, None)
                    except pywintypes.error as e:
                        if e.winerror == 535:
                            pass
                        else:
                            raise
                    client_id += 1
                    t = threading.Thread(target=self._handle_client, args=(pipe, client_id), daemon=True)
                    t.start()
                except pywintypes.error as e:
                    if e.winerror == 109:
                        continue
                    time.sleep(0.1)
                except Exception:
                    time.sleep(0.5)

        t = threading.Thread(target=server_loop, daemon=True)
        t.start()

        if block:
            try:
                while self.running:
                    time.sleep(0.5)
            except KeyboardInterrupt:
                self.stop()

    def stop(self):
        """Stops the server gracefully."""
        self.running = False
