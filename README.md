# 🖐 Finger Counter — AI Hand Gesture Recognition (0–10)

Real-time finger number recognition using **MediaPipe** + **OpenCV**.  
No model training required — works out of the box with your webcam.

## Features
- Detects **0 to 10** fingers across both hands
- Real-time webcam feed with FPS counter
- Per-hand breakdown (Left / Right)
- Large centered number display + word label
- Screenshot capture with `S` key

## Setup

### 1. Create a virtual environment (recommended)
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run
```bash
python app.py
```

## Controls
| Key | Action |
|-----|--------|
| `Q` | Quit   |
| `S` | Save screenshot to `screenshots/` folder |

## How it works

```
Webcam frame
     │
     ▼
MediaPipe Hands  ──► 21 landmarks per hand (3-D coordinates)
     │
     ▼
finger_logic.py  ──► Rule-based finger state detection
     │                  • Thumb: compare x-coordinates
     │                  • Other fingers: compare y-coordinates
     ▼
Count (0-10)     ──► Rendered on screen with OpenCV
```

### Landmark positions used

| Finger | Tip ID | PIP/IP ID |
|--------|--------|-----------|
| Thumb  | 4      | 3         |
| Index  | 8      | 6         |
| Middle | 12     | 10        |
| Ring   | 16     | 14        |
| Pinky  | 20     | 18        |

A finger is counted as **raised** when:
- **Thumb**: tip x-coord is left of IP joint (right hand) or right (left hand)  
- **Other fingers**: tip y-coord is above PIP joint (smaller y = higher on screen)

## File structure
```
finger-counter/
├── app.py            ← main application
├── finger_logic.py   ← finger counting algorithm
├── requirements.txt  ← dependencies
└── README.md
```
