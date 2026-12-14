"""Turn MediaPipe hand landmarks into gestures. No camera code lives here."""

from collections import deque
from math import dist

WRIST = 0
PALM_CENTRE = 9  # knuckle of the middle finger
# (middle joint, tip) for index, middle, ring and pinky. The thumb is ignored:
# it bends sideways and is much harder to judge reliably.
FINGERS = [(6, 8), (10, 12), (14, 16), (18, 20)]

# Tuning values: change these if gestures feel too twitchy or too slow.
HOLD_SECONDS = 0.25      # a pose must last this long to count
SWIPE_WINDOW = 0.4       # a swipe must happen within this time
SWIPE_DISTANCE = 0.25    # fraction of the frame width the hand must travel
SWIPE_COOLDOWN = 1.0     # stops the hand's return from counting as a swipe


def classify_pose(points):
    """Name the pose of one hand, given its 21 (x, y) points in pixels."""
    wrist = points[WRIST]
    # A raised finger's tip is farther from the wrist than its middle joint.
    raised = [dist(wrist, points[tip]) > 1.1 * dist(wrist, points[joint])
              for joint, tip in FINGERS]
    if all(raised):
        return "open_palm"
    if not any(raised):
        return "fist"
    if raised == [True, False, False, False]:
        return "point"
    return None


class GestureDetector:
    """Watches the hand over time and reports each gesture once."""

    def __init__(self):
        self.pose = None              # the current steady pose
        self._candidate = None        # a new pose waiting to become steady
        self._candidate_since = 0.0
        self._trail = deque()         # recent (time, x, y, is_open_palm)
        self._quiet_until = 0.0

    def update(self, landmarks, now, width, height):
        """Process one frame and return the list of gestures that just happened.

        landmarks is MediaPipe's list for one hand, or None if no hand is seen.
        """
        if landmarks is None:
            pose = None
            self._trail.clear()
        else:
            points = [(p.x * width, p.y * height) for p in landmarks]
            pose = classify_pose(points)

        events = []
        if pose != self._candidate:
            self._candidate, self._candidate_since = pose, now
        elif pose != self.pose and now - self._candidate_since >= HOLD_SECONDS:
            self.pose = pose
            if pose is not None:
                events.append(pose)

        if landmarks is not None:
            swipe = self._find_swipe(landmarks[PALM_CENTRE], pose, now)
            if swipe:
                events.append(swipe)
        return events

    def _find_swipe(self, centre, pose, now):
        if now < self._quiet_until:
            return None
        self._trail.append((now, centre.x, centre.y, pose == "open_palm"))
        while now - self._trail[0][0] > SWIPE_WINDOW:
            self._trail.popleft()

        _, start_x, start_y, _ = self._trail[0]
        dx, dy = centre.x - start_x, centre.y - start_y
        # Fast motion blurs the hand, so only most frames need to be open palm.
        open_frames = sum(sample[3] for sample in self._trail)
        if (abs(dx) >= SWIPE_DISTANCE and abs(dx) > 2 * abs(dy)
                and open_frames > len(self._trail) / 2):
            self._trail.clear()
            self._quiet_until = now + SWIPE_COOLDOWN
            return "swipe_right" if dx > 0 else "swipe_left"
        return None
