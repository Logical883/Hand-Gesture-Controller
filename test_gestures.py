"""Tests with made-up hand positions, so no camera is needed."""

import unittest
from types import SimpleNamespace

from gestures import GestureDetector

FRAME = 1000  # a square frame keeps the numbers simple


def hand(raised, x=0.5):
    """Build 21 landmarks. raised is four booleans: index to pinky."""
    points = [SimpleNamespace(x=x, y=0.8) for _ in range(21)]
    points[9] = SimpleNamespace(x=x, y=0.6)
    for up, joint, tip in zip(raised, (6, 10, 14, 18), (8, 12, 16, 20)):
        points[joint] = SimpleNamespace(x=x, y=0.5)
        points[tip] = SimpleNamespace(x=x, y=0.3 if up else 0.7)
    return points


OPEN = [True] * 4
FIST = [False] * 4
POINT = [True, False, False, False]


def run(detector, frames, start=0.0, step=0.05):
    events = []
    for i, landmarks in enumerate(frames):
        events += detector.update(landmarks, start + i * step, FRAME, FRAME)
    return events


class GestureTests(unittest.TestCase):
    def test_each_pose_is_reported_once(self):
        for raised, name in [(OPEN, "open_palm"), (FIST, "fist"), (POINT, "point")]:
            self.assertEqual(run(GestureDetector(), [hand(raised)] * 20), [name])

    def test_brief_flicker_is_ignored(self):
        frames = [hand(FIST)] * 10 + [hand(OPEN)] * 2 + [hand(FIST)] * 10
        self.assertEqual(run(GestureDetector(), frames), ["fist"])

    def test_swipes(self):
        for xs, name in [((0.2, 0.3, 0.4, 0.5), "swipe_right"),
                         ((0.8, 0.7, 0.6, 0.5), "swipe_left")]:
            frames = [hand(OPEN, x) for x in xs]
            self.assertEqual(run(GestureDetector(), frames), [name])

    def test_return_movement_is_not_a_second_swipe(self):
        xs = (0.2, 0.3, 0.4, 0.5, 0.4, 0.3, 0.2)
        events = run(GestureDetector(), [hand(OPEN, x) for x in xs])
        self.assertEqual([e for e in events if e.startswith("swipe")], ["swipe_right"])

    def test_slow_movement_is_not_a_swipe(self):
        frames = [hand(OPEN, 0.2 + i * 0.01) for i in range(50)]
        self.assertEqual(run(GestureDetector(), frames), ["open_palm"])

    def test_moving_fist_is_not_a_swipe(self):
        frames = [hand(FIST, x) for x in (0.2, 0.3, 0.4, 0.5)]
        self.assertEqual(run(GestureDetector(), frames), [])


if __name__ == "__main__":
    unittest.main()
