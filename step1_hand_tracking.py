"""Step 1: show the webcam feed with MediaPipe hand landmarks. Press q to quit."""

import sys
import time
from pathlib import Path

import cv2
import mediapipe as mp

MODEL_PATH = Path(__file__).parent / "models" / "hand_landmarker.task"

# Pairs of landmark numbers to join with a line. 0 is the wrist, and each
# finger is four points ending at its tip: 4, 8, 12, 16, 20.
CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),         # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),         # index
    (9, 10), (10, 11), (11, 12),            # middle
    (13, 14), (14, 15), (15, 16),           # ring
    (0, 17), (17, 18), (18, 19), (19, 20),  # pinky
    (5, 9), (9, 13), (13, 17),              # palm
]

vision = mp.tasks.vision


def draw_hand(frame, landmarks):
    height, width = frame.shape[:2]
    # Landmarks are fractions of the image size (0 to 1), so scale to pixels.
    points = [(int(p.x * width), int(p.y * height)) for p in landmarks]
    for start, end in CONNECTIONS:
        cv2.line(frame, points[start], points[end], (255, 255, 255), 2)
    for number, point in enumerate(points):
        cv2.circle(frame, point, 4, (0, 200, 0), -1)
        cv2.putText(frame, str(number), point,
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)


def main():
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

    try:
        with vision.HandLandmarker.create_from_options(options) as landmarker:
            start_time = time.monotonic()
            while True:
                ok, frame = camera.read()
                if not ok:
                    print("The webcam stopped sending frames.")
                    break

                frame = cv2.flip(frame, 1)  # mirror, so it feels natural
                # OpenCV uses BGR colour order; MediaPipe expects RGB.
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                timestamp_ms = int((time.monotonic() - start_time) * 1000)
                result = landmarker.detect_for_video(image, timestamp_ms)

                for landmarks in result.hand_landmarks:
                    draw_hand(frame, landmarks)

                status = "Hand detected" if result.hand_landmarks else "No hand"
                cv2.putText(frame, status, (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.imshow("Hand tracking - press q to quit", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
