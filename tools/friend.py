"""Fake second DeathLink player for live tests (taken from Attack of the Saiyans): needs a slot named "Friend".

    python tools/friend.py listen   # print the deaths received
    python tools/friend.py kill     # send one death, then quit
"""
import asyncio
import json
import sys
import time
import uuid

import websockets


async def main(mode: str) -> None:
    async with websockets.connect("ws://localhost:38281") as ws:
        await ws.recv()  # RoomInfo
        await ws.send(json.dumps([{
            "cmd": "Connect", "game": "APQuest", "name": "Friend", "password": "", "uuid": str(uuid.uuid4()),
            "version": {"major": 0, "minor": 6, "build": 8, "class": "Version"},
            "items_handling": 0, "tags": ["DeathLink"], "slot_data": False,
        }]))
        while True:
            for packet in json.loads(await ws.recv()):
                if packet["cmd"] in ("Connected", "ConnectionRefused"):
                    print(packet["cmd"], packet.get("errors", ""), flush=True)
                    if mode == "kill":
                        await ws.send(json.dumps([{"cmd": "Bounce", "tags": ["DeathLink"], "data": {
                            "time": time.time(), "source": "Friend", "cause": "Friend fell (test)"}}]))
                        await asyncio.sleep(1)
                        print("death sent", flush=True)
                        return
                elif packet["cmd"] == "Bounced" and "DeathLink" in packet.get("tags", []):
                    print("DEATH RECEIVED:", packet["data"], flush=True)


asyncio.run(main(sys.argv[1]))
