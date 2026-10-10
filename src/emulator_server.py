#!/usr/bin/env python3
"""
OpenHighlights Universal Developer Emulator Server
Author: OpenHighlights Project
Description:
    Fully compliant local IPC server implementing NVIDIA Highlights (GfeSDK) protocol
    over the Windows Named Pipe (`\\\\.\\pipe\\NvMessageBusBroadcast`).
    Allows game developers to integrate, test, and debug NVIDIA Highlights in their games
    on ANY GPU (AMD, Intel, NVIDIA) without GeForce Experience.
"""
import os
import sys
import time
import json
import uuid
import struct
import signal
import threading
import win32pipe
import win32file
import pywintypes

# Force UTF-8 terminal encoding
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

# Ensure proto directory is in sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
PROTO_DIR = os.path.join(PROJECT_DIR, "proto")
if PROTO_DIR not in sys.path:
    sys.path.insert(0, PROTO_DIR)

import BusMessage_pb2
import sdk_pb2

PIPE_NAME = r"\\.\pipe\NvMessageBusBroadcast"
EVENTS_LOG_PATH = os.path.join(PROJECT_DIR, "events_log.jsonl")

# ANSI Color codes for readable developer terminal
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"

def print_banner():
    banner = f"""{Colors.CYAN}{Colors.BOLD}
========================================================================
   __                     _   _ _       _     _ _       _     _       
  / /  ___   ___ __ _  __| | | | (_) __ _| |__ | (_) __ _| |__ | |_ ___ 
 / /  / _ \\ / __/ _` |/ _` | | |_| |/ _` | '_ \\| | |/ _` | '_ \\| __/ __|
/ /__| (_) | (_| (_| | (_| | |  _  | (_| | | | | | | (_| | | | | |_\\__ \\
\\____/\\___/ \\___\\__,_|\\__,_| |_| |_|\\__, |_| |_|_|_|\\__, |_| |_|\\__|___/
                                    |___/           |___/                
========================================================================
  Universal NVIDIA Highlights Developer Emulator & Debug Server
  Target Pipe: {PIPE_NAME}
  Log File:    {EVENTS_LOG_PATH}
========================================================================{Colors.RESET}
"""
    print(banner)

def log(msg, level="INFO"):
    ts = time.strftime("%H:%M:%S")
    color = Colors.CYAN
    if level == "EVENT":
        color = Colors.GREEN
    elif level == "WARN":
        color = Colors.YELLOW
    elif level == "ERROR":
        color = Colors.RED
    elif level == "SDK":
        color = Colors.MAGENTA
    print(f"{color}[{ts}][{level}]{Colors.RESET} {msg}", flush=True)

def record_event_json(event_data):
    """Appends received SDK highlight events to events_log.jsonl for testing and assertion."""
    event_data["timestamp_epoch"] = time.time()
    event_data["timestamp_iso"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    try:
        with open(EVENTS_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(event_data, ensure_ascii=False) + "\n")
    except Exception as e:
        log(f"Failed to record event to JSON: {e}", "WARN")

def send_bus_message(pipe, msg):
    """Serializes a Protobuf BusMessage with 4-byte big-endian length prefix."""
    payload = msg.SerializeToString()
    header = struct.pack(">I", len(payload))
    win32file.WriteFile(pipe, header)
    win32file.WriteFile(pipe, payload)

def handle_client(pipe, client_id):
    """Processes messages from a connected game instance."""
    log(f"Game process #{client_id} connected to MessageBus!", "INFO")
    active_game_name = "Unknown"

    try:
        while True:
            # 1. Read 4-byte length prefix
            hr, header = win32file.ReadFile(pipe, 4)
            if not header or len(header) < 4:
                log(f"Client #{client_id} disconnected.", "INFO")
                break
            length = struct.unpack(">I", header)[0]

            # 2. Read full payload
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
                log(f"Incomplete payload received: {len(payload)}/{length}", "WARN")
                break

            bus_msg = BusMessage_pb2.BusMessage()
            bus_msg.ParseFromString(payload)

            # Bus join handshake
            if bus_msg.joined:
                log(f"RECV Bus JOIN: {bus_msg.source_system}:{bus_msg.source_module} (uid: {bus_msg.uniqueid})", "INFO")
                
                # Broadcaster response with NvNode:SDKAPI peer announcement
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
                send_bus_message(pipe, join_reply)

                # NvNode presence broadcast
                nv_join = BusMessage_pb2.BusMessage()
                nv_join.uniqueid = str(uuid.uuid4())
                nv_join.source_system = "NvNode"
                nv_join.source_module = "SDKAPI"
                nv_join.joined = True
                send_bus_message(pipe, nv_join)
                log("  -> Sent Handshake ACK and announced NvNode:SDKAPI online.", "INFO")

            # Embedded GfeSDK IPC request
            elif bus_msg.HasField("generic") and bus_msg.generic.data:
                try:
                    sdk_msg = sdk_pb2.SDKIPCMessage()
                    sdk_msg.ParseFromString(bus_msg.generic.data)
                    which = sdk_msg.WhichOneof("message")

                    if which == "request":
                        req = sdk_msg.request
                        req_type = req.WhichOneof("request")
                        log(f"RECV SDK Request: {Colors.BOLD}{req_type}{Colors.RESET}", "SDK")

                        # Default standard success response
                        resp_sdk = sdk_pb2.SDKIPCMessage()
                        resp_sdk.response.retval = 0  # NVGSDK_SUCCESS
                        resp_sdk.response.retstatus = "SUCCESS"

                        if req_type == "createSDKInstanceRequest":
                            cr = req.createSDKInstanceRequest
                            active_game_name = cr.gameName or cr.client or "Unknown Game"
                            log(f"  Game Title: {Colors.GREEN}'{active_game_name}'{Colors.RESET} (PID: {cr.clientPID})", "SDK")
                            
                            inst_resp = resp_sdk.response.createSDKInstanceResponse
                            inst_resp.installedGfeVersion = "3.28.0.412"
                            inst_resp.installedGfeSDKIPCVersionMajor = 1
                            inst_resp.installedGfeSDKIPCVersionMinor = 0
                            
                            # Grant all requested permission scopes
                            requested_scopes = cr.scopes if cr.scopes else [1, 2, 3, 4, 5, 6, 7]
                            for sc in requested_scopes:
                                sp = inst_resp.scopePermission.add()
                                sp.scope = sc
                                sp.permission = 1  # Granted
                            log(f"  Granted Scopes: {list(requested_scopes)}", "SDK")

                            record_event_json({
                                "type": "CREATE_SDK_INSTANCE",
                                "game_name": active_game_name,
                                "pid": cr.clientPID,
                                "scopes": list(requested_scopes)
                            })

                        elif req_type == "configureHighlightsRequest":
                            ch = req.configureHighlightsRequest
                            table_info = []
                            for h in ch.highlightTable:
                                table_info.append(h.highlightId)
                            log(f"  Registered {len(table_info)} Highlight Events: {Colors.GREEN}{table_info}{Colors.RESET}", "SDK")
                            
                            record_event_json({
                                "type": "CONFIGURE_HIGHLIGHTS",
                                "game_name": active_game_name,
                                "events": table_info
                            })

                        elif req_type == "openGroupRequest":
                            og = req.openGroupRequest
                            log(f"  Match / Session Started: GroupId='{Colors.YELLOW}{og.groupId}{Colors.RESET}'", "EVENT")
                            record_event_json({
                                "type": "OPEN_GROUP",
                                "game_name": active_game_name,
                                "group_id": og.groupId
                            })

                        elif req_type == "closeGroupRequest":
                            cg = req.closeGroupRequest
                            log(f"  Match / Session Ended: GroupId='{Colors.YELLOW}{cg.groupId}{Colors.RESET}' (destroyHighlights={cg.destroyHighlights})", "EVENT")
                            record_event_json({
                                "type": "CLOSE_GROUP",
                                "game_name": active_game_name,
                                "group_id": cg.groupId,
                                "destroy": cg.destroyHighlights
                            })

                        elif req_type == "setVideoHighlightRequest":
                            vh = req.setVideoHighlightRequest
                            log(f"  {Colors.BOLD}{Colors.GREEN}[*] HIGHLIGHT TRIGGERED!{Colors.RESET} ID: '{Colors.GREEN}{vh.highlightId}{Colors.RESET}', Group: '{vh.groupId}', Window: [{vh.startDelta}ms .. {vh.endDelta}ms]", "EVENT")
                            record_event_json({
                                "type": "SET_VIDEO_HIGHLIGHT",
                                "game_name": active_game_name,
                                "highlight_id": vh.highlightId,
                                "group_id": vh.groupId,
                                "start_delta_ms": vh.startDelta,
                                "end_delta_ms": vh.endDelta
                            })

                        elif req_type == "setScreenshotHighlightRequest":
                            sh = req.setScreenshotHighlightRequest
                            log(f"  [*] SCREENSHOT TRIGGERED: ID='{sh.highlightId}', Group='{sh.groupId}'", "EVENT")
                            record_event_json({
                                "type": "SET_SCREENSHOT_HIGHLIGHT",
                                "game_name": active_game_name,
                                "highlight_id": sh.highlightId,
                                "group_id": sh.groupId
                            })

                        elif req_type == "getUserConfigRequest":
                            uc = resp_sdk.response.getUserConfigResponse
                            uc.gameEnabled = True

                        elif req_type == "getUILanguageRequest":
                            resp_sdk.response.getUILanguageResponse.localeName = "en-US"

                        elif req_type == "isClientAliveRequest":
                            resp_sdk.response.isClientAliveResponse.alive = True

                        elif req_type == "openGroupSummaryRequest":
                            log("  In-game Highlights Summary opened by game UI.", "INFO")

                        # Wrap and send response back over Bus
                        reply_bus = BusMessage_pb2.BusMessage()
                        reply_bus.uniqueid = str(uuid.uuid4())
                        reply_bus.reference_uniqueid = bus_msg.uniqueid
                        reply_bus.source_system = "NvNode"
                        reply_bus.source_module = "SDKAPI"
                        reply_bus.target_system = bus_msg.source_system
                        reply_bus.target_module = bus_msg.source_module
                        reply_bus.status.code = BusMessage_pb2.BusMessage.Status.Completed
                        reply_bus.generic.type = 2  # Response
                        reply_bus.generic.data = resp_sdk.SerializeToString()
                        
                        send_bus_message(pipe, reply_bus)

                except Exception as e:
                    log(f"Error parsing SDK message: {e}", "ERROR")

    except pywintypes.error as e:
        log(f"Client #{client_id} pipe error: {e}", "WARN")
    except Exception as e:
        log(f"Client #{client_id} exception: {e}", "ERROR")
    finally:
        try:
            win32file.CloseHandle(pipe)
        except Exception:
            pass
        log(f"Client #{client_id} connection closed.", "INFO")

def run_server():
    print_banner()
    log("Starting Named Pipe Listener...", "INFO")
    client_id = 0

    while True:
        try:
            pipe = win32pipe.CreateNamedPipe(
                PIPE_NAME,
                win32pipe.PIPE_ACCESS_DUPLEX,
                win32pipe.PIPE_TYPE_BYTE | win32pipe.PIPE_READMODE_BYTE | win32pipe.PIPE_WAIT,
                win32pipe.PIPE_UNLIMITED_INSTANCES,
                65536,
                65536,
                0,
                None
            )
            log(f"Waiting for game connection on {PIPE_NAME}...", "INFO")
            try:
                win32pipe.ConnectNamedPipe(pipe, None)
            except pywintypes.error as e:
                if e.winerror == 535:  # ERROR_PIPE_CONNECTED
                    pass
                else:
                    raise
            client_id += 1
            t = threading.Thread(target=handle_client, args=(pipe, client_id), daemon=True)
            t.start()
        except pywintypes.error as e:
            if e.winerror == 109:  # ERROR_BROKEN_PIPE
                continue
            log(f"Pipe creation error: {e}", "ERROR")
            time.sleep(0.1)
        except KeyboardInterrupt:
            log("Server stopped by user.", "INFO")
            break
        except Exception as e:
            log(f"Unexpected server error: {e}", "ERROR")
            time.sleep(1)

if __name__ == "__main__":
    run_server()
