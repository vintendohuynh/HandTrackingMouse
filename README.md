# Hand Tracking Mouse Control

A simple hand tracking application that uses your laptop camera to track your hand and control the mouse cursor.

## Features

- **Hand Detection**: Uses MediaPipe to detect and track your hand in real-time
- **Mouse Control**: Move your index finger to control the mouse cursor
- **Click Gesture**: Pinch your index finger and thumb together to perform a click
- **Visual Feedback**: Shows hand landmarks and tracking information on screen

## Requirements

- Python 3.7 or higher
- Webcam/Camera

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:

```bash
python hand_tracker.py
```

2. **Controls**:
   - Move your **index finger** to control the mouse cursor
   - **Pinch** your index finger and thumb together to click
   - Press **'q'** to quit the application

## How It Works

1. **Hand Detection**: MediaPipe's hand tracking solution detects up to 21 hand landmarks
2. **Index Finger Tracking**: The tip of the index finger (landmark 8) is mapped to screen coordinates
3. **Smoothing**: Mouse movements are smoothed for better control
4. **Click Detection**: Distance between index finger and thumb tips is calculated; when they're close enough, a click is triggered

## Troubleshooting

- **Camera not working**: Make sure no other application is using your camera
- **Permission denied**: Grant camera permissions to your terminal/Python
- **Laggy performance**: Try reducing the camera resolution or adjusting the smoothing factor in the code
- **Mouse moving too fast/slow**: Adjust the `smoothing_factor` variable (higher = slower, lower = faster)

## Customization

You can modify these parameters in `hand_tracker.py`:

- `smoothing_factor`: Controls mouse movement smoothness (0-1, default: 0.5)
- `click_threshold`: Distance threshold for pinch-to-click (default: 0.05)
- `min_detection_confidence`: Hand detection confidence (default: 0.7)
- `min_tracking_confidence`: Hand tracking confidence (default: 0.7)

## Notes

- Works best in good lighting conditions
- Keep your hand within the camera frame
- The application uses your primary display's resolution
