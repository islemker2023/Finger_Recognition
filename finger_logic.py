"""
finger_logic.py
---------------
Core logic for counting fingers from MediaPipe hand landmarks.

Supports 0-10 using both hands.
"""

import mediapipe as mp

# Finger tip landmark IDs (MediaPipe convention)
FINGER_TIPS = [4, 8, 12, 16, 20]   # Thumb, Index, Middle, Ring, Pinky
FINGER_PIPS = [3, 6, 10, 14, 18]   # Second joints (for non-thumb fingers)


def count_fingers_one_hand(hand_landmarks, handedness: str) -> int:
    """
    Count raised fingers for a single hand.

    Args:
        hand_landmarks: MediaPipe hand landmark object.
        handedness: 'Left' or 'Right' (as reported by MediaPipe).

    Returns:
        Integer count of raised fingers (0-5).
    """
    lm = hand_landmarks.landmark
    count = 0

    # --- Thumb ---
    # MediaPipe labels hands from the camera's perspective (mirrored).
    # For a right hand, thumb tip (x) is to the LEFT of its IP joint when open.
    # For a left hand, thumb tip (x) is to the RIGHT of its IP joint when open.
    if handedness == "Right":
        if lm[FINGER_TIPS[0]].x < lm[FINGER_PIPS[0]].x:
            count += 1
    else:  # Left
        if lm[FINGER_TIPS[0]].x > lm[FINGER_PIPS[0]].x:
            count += 1

    # --- Other four fingers ---
    # A finger is "up" when its tip y-coordinate is above (smaller) its PIP joint.
    for tip, pip in zip(FINGER_TIPS[1:], FINGER_PIPS[1:]):
        if lm[tip].y < lm[pip].y:
            count += 1

    return count


def count_fingers(results) -> dict:
    """
    Count fingers across all detected hands (up to 2).

    Args:
        results: MediaPipe Hands result object.

    Returns:
        dict with keys:
            'total'   : int, total fingers shown (0-10)
            'hands'   : list of dicts per hand {'side': str, 'count': int}
            'detected': bool, whether any hand was found
    """
    output = {"total": 0, "hands": [], "detected": False}

    if not results.multi_hand_landmarks:
        return output

    output["detected"] = True

    for hand_landmarks, classification in zip(
        results.multi_hand_landmarks, results.multi_handedness
    ):
        side = classification.classification[0].label  # 'Left' or 'Right'
        c = count_fingers_one_hand(hand_landmarks, side)
        output["hands"].append({"side": side, "count": c})
        output["total"] += c

    return output
