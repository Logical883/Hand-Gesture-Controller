"""Send gestures and hand position over WebSocket. Press q to quit."""

import asyncio
import json
import sys
import threading

from websockets.asyncio.server import broadcast, serve

import gesture_demo

HOST = "127.0.0.1"  # only programs on this computer can connect
PORT = 8765


class GestureServer:
    """A WebSocket server running in a background thread.

    The camera window has to stay on the main thread on macOS, so the server
    gets its own thread with its own asyncio loop.
    """

    def __init__(self, host=HOST, port=PORT):
        self._host, self._port = host, port
        self._ready = threading.Event()
        self._error = None
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()
        self._ready.wait()
        if self._error:
            raise self._error

    def send(self, gesture):
        """Send a gesture to every connected client. Safe to call anywhere."""
        self._broadcast({"gesture": gesture})

    def send_position(self, x):
        """Send where the hand is, from 0 (left) to 1 (right)."""
        self._broadcast({"hand_x": round(x, 3)})

    def _broadcast(self, data):
        message = json.dumps(data)
        self._loop.call_soon_threadsafe(
            lambda: broadcast(self._server.connections, message))

    def stop(self):
        self._loop.call_soon_threadsafe(self._stopping.set)
        self._thread.join()

    def _run(self):
        try:
            asyncio.run(self._serve())
        except OSError as error:  # for example, the port is already in use
            self._error = error
        finally:
            self._ready.set()

    async def _serve(self):
        self._loop = asyncio.get_running_loop()
        self._stopping = asyncio.Event()
        async with serve(self._handle, self._host, self._port) as server:
            self._server = server
            self._ready.set()
            await self._stopping.wait()

    async def _handle(self, connection):
        print("Client connected")
        await connection.wait_closed()
        print("Client disconnected")


def main():
    server = GestureServer()
    try:
        server.start()
    except OSError as error:
        sys.exit(f"Could not start the server on port {PORT}: {error}")

    print(f"Sending gestures on ws://{HOST}:{PORT}")
    try:
        gesture_demo.main(on_event=server.send, on_hand=server.send_position)
    finally:
        server.stop()


if __name__ == "__main__":
    main()
