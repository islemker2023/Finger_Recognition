"""
app.py
------
Real-time finger number recognition via webcam.

Controls:
    Q  — quit
    S  — save a screenshot
"""

import cv2
import mediapipe as mp
import time
import os
from finger_logic import count_fingers

# ── MediaPipe setup ──────────────────────────────────────────────────────────
mp_hands = mp.solutions.hands
mp_draw  = mp.solutions.drawing_utils
mp_style = mp.solutions.drawing_styles

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.75,
    min_tracking_confidence=0.6,
)

# ── Webcam ───────────────────────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Cannot open webcam. Check that it is connected and not in use.")

cap.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# ── Display helpers ──────────────────────────────────────────────────────────
FONT       = cv2.FONT_HERSHEY_DUPLEX
BIG_FONT   = 4.0
SMALL_FONT = 0.8
WHITE      = (255, 255, 255)
BLACK      = (0,   0,   0)
GREEN      = (0, 220,  80)
CYAN       = (0, 230, 230)
YELLOW     = (0, 220, 255)
OVERLAY_H  = 110   # height of the top info bar

NUMBER_WORDS = [
    "Zero", "One", "Two", "Three", "Four", "Five",
    "Six", "Seven", "Eight", "Nine", "Ten",
]

prev_time = 0

os.makedirs("screenshots", exist_ok=True)

print("🖐  Finger Counter started — press Q to quit, S to screenshot")

while True:
    ok, frame = cap.read()
    if not ok:
        print("Frame grab failed — retrying...")
        continue

    # Flip so the view acts like a mirror
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]

    # ── Run MediaPipe ────────────────────────────────────────────────────────
    rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)
    info    = count_fingers(results)

    # ── Draw hand landmarks ──────────────────────────────────────────────────
    if results.multi_hand_landmarks:
        for hl in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame, hl, mp_hands.HAND_CONNECTIONS,
                mp_style.get_default_hand_landmarks_style(),
                mp_style.get_default_hand_connections_style(),
            )

    # ── Dark overlay bar at the top ──────────────────────────────────────────
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, OVERLAY_H), BLACK, -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

    # ── FPS ──────────────────────────────────────────────────────────────────
    cur_time = time.time()
    fps      = 1 / max(cur_time - prev_time, 1e-6)
    prev_time = cur_time
    cv2.putText(frame, f"FPS: {fps:.0f}", (w - 130, 35),
                FONT, SMALL_FONT, CYAN, 1)

    # ── Per-hand counts ──────────────────────────────────────────────────────
    for i, hdata in enumerate(info["hands"]):
        label = f"{hdata['side']} hand: {hdata['count']}"
        cv2.putText(frame, label, (15, 35 + i * 35),
                    FONT, SMALL_FONT, YELLOW, 1)

    # ── Big total number ─────────────────────────────────────────────────────
    if info["detected"]:
        total = info["total"]
        word  = NUMBER_WORDS[min(total, 10)]
        text  = str(total)

        # Shadow
        cv2.putText(frame, text, (w // 2 - 54, h // 2 + 54),
                    FONT, BIG_FONT, BLACK, 14)
        # Main digit
        cv2.putText(frame, text, (w // 2 - 54, h // 2 + 54),
                    FONT, BIG_FONT, GREEN, 8)
        # Word label beneath digit
        cv2.putText(frame, word,
                    (w // 2 - len(word) * 11, h // 2 + 100),
                    FONT, 1.1, WHITE, 2)
    else:
        cv2.putText(frame, "Show your hand(s)...",
                    (w // 2 - 230, h // 2),
                    FONT, 1.0, (160, 160, 160), 2)

    # ── Controls hint ────────────────────────────────────────────────────────
    cv2.putText(frame, "Q: Quit   S: Screenshot",
                (15, h - 15), FONT, 0.6, (140, 140, 140), 1)

    cv2.imshow("Finger Counter  (0-10)", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    elif key == ord("s"):
        fname = f"screenshots/capture_{int(time.time())}.png"
        cv2.imwrite(fname, frame)
        print(f"📸  Screenshot saved → {fname}")

cap.release()
cv2.destroyAllWindows()
print("👋  Finger Counter stopped.")
