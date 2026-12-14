"""Recognise gestures from the webcam. Press q to quit."""

import sys
import time

import cv2
import mediapipe as mp

from gestures import PALM_CENTRE, GestureDetector
from hand_tracking import MODEL_PATH, draw_hand

vision = mp.tasks.vision


def show_text(frame, text, row):
    cv2.putText(frame, text, (10, 30 + 35 * row),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)


def main(on_event=None, on_hand=None):
    """Run the webcam loop.

    on_event(gesture) is called for each gesture, and on_hand(x) for each frame
    with a hand in it, where x runs from 0 (left edge) to 1 (right edge).
    """
    if not MODEL_PATH.exists():
        sys.exit(f"Model file not found: {MODEL_PATH}")

    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
    )

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        sys.exit("Could not open the webcam. On macOS, allow camera access for "
                 "your terminal in System Settings > Privacy & Security > Camera.")

    detector = GestureDetector()
    last_event = "-"
    try:
        with vision.HandLandmarker.create_from_options(options) as landmarker:
            start_time = time.monotonic()
            while True:
                ok, frame = camera.read()
                if not ok:
                    print("The webcam stopped sending frames.")
                    break

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                now = time.monotonic() - start_time
                result = landmarker.detect_for_video(image, int(now * 1000))

                hand = result.hand_landmarks[0] if result.hand_landmarks else None
                if hand:
                    draw_hand(frame, hand)
                    if on_hand:
                        on_hand(hand[PALM_CENTRE].x)
                height, width = frame.shape[:2]
                for event in detector.update(hand, now, width, height):
                    last_event = event
                    print(event)
                    if on_event:
                        on_event(event)

                show_text(frame, f"Pose: {detector.pose or '-'}", 0)
                show_text(frame, f"Last gesture: {last_event}", 1)
                cv2.imshow("Gestures - press q to quit", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
