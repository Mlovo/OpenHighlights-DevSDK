# NVIDIA Highlights Protocol & IPC Architecture Guide

This document describes the internal communication protocol used by NVIDIA Highlights (GfeSDK) and how the **OpenHighlights Emulator** intercepts and handles it.

---

## 1. System Overview & Architecture

When a game utilizes NVIDIA Highlights, it does not communicate directly with the graphics driver. Instead, it uses an out-of-process IPC bus:

```
[ Game Executable ]
       │
  (Load DLL)
       ▼
 [ GfeSDK.dll ]
       │
  (Registry lookup: HKLM\SOFTWARE\NVIDIA Corporation\NvContainer\ModuleMap)
       ▼
 [ MessageBus.dll ] (Signed transport library)
       │
  (Windows Named Pipe: \\.\pipe\NvMessageBusBroadcast)
       ▼
 [ OpenHighlights Emulator Server ]
```

### IPC Channel Details
* **Transport:** Windows Named Pipe
* **Pipe Name:** `\\.\pipe\NvMessageBusBroadcast`
* **Framing:** 4-byte big-endian unsigned integer indicating payload length (`uint32_be`), followed by the raw bytes.
* **Serialization:** Google Protocol Buffers (v2/v3).

---

## 2. Protobuf Message Hierarchy

The communication uses two layered protobuf definitions:

1. **`BusMessage` (`proto/BusMessage.proto`)**:
   Transport-layer envelope managing peer addressing, routing, unique message IDs, and delivery acknowledgments.
2. **`SDKIPCMessage` (`proto/sdk.proto`)**:
   Application-layer payload serialized into the `generic.data` field of `BusMessage`.

---

## 3. Handshake & Message Flow

### Phase 1: Bus Discovery & Registration
```mermaid
sequenceDiagram
    participant Game as Game (MessageBus.dll)
    participant Server as OpenHighlights Server

    Game->>Server: BusMessage (joined = true, source = Game:ClientAPI)
    Server-->>Game: BusMessage (reply, bus_peer: NvNode:SDKAPI)
    Server-->>Game: BusMessage (NvNode:SDKAPI joined = true)
```

1. **Client Join:** Game sends a `BusMessage` with `joined: true` announcing its presence.
2. **Server Ack:** Emulator responds with a `BusMessage` referencing the client's `uniqueid`, listing `NvNode:SDKAPI` in its `bus_peer` table.
3. **Presence Broadcast:** Emulator broadcasts that `NvNode:SDKAPI` is online.

---

### Phase 2: SDK Initialization (`createSDKInstanceRequest`)
```mermaid
sequenceDiagram
    participant Game as Game
    participant Server as OpenHighlights Server

    Game->>Server: createSDKInstanceRequest(gameName, clientPID, scopes)
    Server-->>Game: createSDKInstanceResponse(GfeVersion: 3.28, scopes: ALL_GRANTED)
```

The game requests scopes:
* `1` - HIGHLIGHTS
* `2` - HIGHLIGHTS_RECORD_VIDEO
* `3` - HIGHLIGHTS_RECORD_SCREENSHOT
* `4` - HIGHLIGHTS_OPEN_SUMMARY

The emulator grants all requested scopes (`permission = 1`), signaling to the game that recording capabilities are fully available.

---

### Phase 3: Highlights Configuration (`configureHighlightsRequest`)
The game defines its highlight table:
* `highlightId`: String ID (e.g. `KILL`, `DOWNED`, `HEADSHOT`).
* `highlightDefaultSetting`: 1 (Enabled).
* `highlightSignificanceTranslationTable`: Localized strings shown in settings or overlay.

---

### Phase 4: Match Lifecycle & Trigger Events
1. **`openGroupRequest`**:
   Called when entering a match or round with a `groupId` (e.g. `match_42`).
2. **`setVideoHighlightRequest`**:
   Sent in real time when a highlight occurs:
   * `groupId`: Match session identifier.
   * `highlightId`: The event that occurred.
   * `startDelta`: Milliseconds before event (negative, e.g. `-15000` = 15s before).
   * `endDelta`: Milliseconds after event (positive, e.g. `+5000` = 5s after).
3. **`closeGroupRequest`**:
   Called when the match ends.

---

## 4. Testing with Simulated Games

With OpenHighlights:
1. Run `run_emulator.bat`.
2. Launch your game or run `test_client.bat`.
3. All events are logged with millisecond timestamps to the interactive terminal and can be processed by your custom scripts.

---

## 5. Building Your Own Custom Clipper or Replay Tool

When building a highlight recorder for players (e.g. using Direct3D, FFmpeg, or OBS):

1. **Calculate the Combat Window:**
   When `setVideoHighlightRequest` arrives:
   - `startDelta` (typically `-15000` to `-20000` ms) is how far back the combat started.
   - `endDelta` (typically `+3000` to `+5000` ms) is how much follow-through time is needed after the frag.
2. **Buffer Flush:**
   - Keep a ring buffer (e.g. 60s in RAM or disk).
   - Upon the trigger, wait `(endDelta + padding)` ms, then slice the video from `now - (abs(startDelta) + padding)` to `now`.
3. **Multi-Kill Coalescing:**
   - If a second `setVideoHighlightRequest` arrives before the current clip finishes saving, extend the recording window rather than creating two fragmented, overlapping videos.
