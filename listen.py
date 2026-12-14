"""Print the messages server.py sends. Press Ctrl+C to quit."""

from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect

from server import HOST, PORT


def main():
    try:
        with connect(f"ws://{HOST}:{PORT}") as connection:
            print("Connected. Waiting for gestures...")
            for message in connection:
                if "gesture" in message:  # skip the constant position updates
                    print(message)
        print("The server closed the connection.")
    except OSError:
        print("Could not connect. Start server.py first.")
    except ConnectionClosed:
        print("The connection dropped.")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
