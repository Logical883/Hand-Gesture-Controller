# Hand Gesture Controller

Control web pages with your hand using only a webcam. Python reads your hand
with [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker),
recognises gestures, and sends them over a WebSocket to the browser.

It includes three pages:

- **Star Catcher** (`web/game.html`): move your hand to catch falling stars and dodge rocks.
- **Slideshow** (`web/slides.html`): swipe to change slides.
- **Gesture viewer** (`web/index.html`): see each gesture as it is recognised.

## Getting started

You need a webcam and Python 3. The project was built on macOS with Python 3.14.

```bash
git clone https://github.com/Logical883/Hand-Gesture-Controller.git
cd Hand-Gesture-Controller
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

The hand-tracking model is included in `models/`.

Start the server, which opens a camera window:

```bash
.venv/bin/python server.py
```

Then open a page in your browser. On macOS:

```bash
open web/game.html
```

On other systems, double-click the file. The page shows **Connected** once it
reaches the server. To stop, click the camera window and press `q`.

On macOS, if the camera does not open, allow your terminal to use it in
**System Settings > Privacy & Security > Camera**.

## Gestures

| Gesture | Game | Slideshow |
|---|---|---|
| Move your hand | Moves the basket | - |
| Fist or open palm | Start or play again | - |
| Swipe left | - | Next slide |
| Swipe right | - | Previous slide |
| Point | - | - |

The gesture viewer reacts to all five gestures. In the game, click once to turn
on sound. In the slideshow, the arrow keys also work.

## How it works

1. MediaPipe finds 21 points on your hand in each webcam frame.
2. `gestures.py` works out the pose from which fingers are raised, and detects
   swipes from how the hand moves.
3. `server.py` sends messages to the browser at `ws://127.0.0.1:8765`:
   - `{"gesture": "swipe_left"}` when a gesture happens
   - `{"hand_x": 0.42}` for the hand's position, from 0 (left) to 1 (right)
4. `web/gesture-client.js` receives them, and each page decides what to do.

## Project files

| File | Purpose |
|---|---|
| `server.py` | Runs the camera and the WebSocket server |
| `gestures.py` | Gesture recognition logic |
| `gesture_demo.py` | Recognises gestures without the server |
| `hand_tracking.py` | Shows the hand points only |
| `listen.py` | Prints the gestures the server sends |
| `test_gestures.py` | Tests for the gesture logic |

Run the tests, which need no camera:

```bash
.venv/bin/python -m unittest test_gestures
```
