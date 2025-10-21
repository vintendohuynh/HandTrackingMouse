import cv2
import mediapipe as mp
import pyautogui
import numpy as np

# Initialize MediaPipe Hand solution
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Get screen size
screen_width, screen_height = pyautogui.size()

# Configure PyAutoGUI
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

# Initialize hand tracking
hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=1
)

# Initialize webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Get camera frame size
cam_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
cam_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# Smoothing variables
smooth_x, smooth_y = 0, 0
smoothing_factor = 0.5

# Click detection variables
prev_distance = 0
click_threshold = 0.05

# Scroll detection variables
prev_two_finger_y = None
scroll_threshold = 0.02
scroll_cooldown = 0
scroll_cooldown_frames = 3

print("Hand Tracking Mouse Control Started!")
print("- Move your index finger to control the mouse")
print("- Pinch index finger and thumb together to click")
print("- Raise index and middle fingers (✌️) and move up/down to scroll")
print("- Press 'q' to quit")

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Failed to capture frame")
        continue
    
    # Flip frame horizontally for mirror effect
    frame = cv2.flip(frame, 1)
    
    # Convert BGR to RGB
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process the frame with MediaPipe
    results = hands.process(rgb_frame)
    
    # Draw hand landmarks and control mouse
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw hand landmarks on frame
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )
            
            # Get finger tip coordinates
            index_finger_tip = hand_landmarks.landmark[8]  # Index finger tip
            middle_finger_tip = hand_landmarks.landmark[12]  # Middle finger tip
            thumb_tip = hand_landmarks.landmark[4]  # Thumb tip
            
            # Get finger PIP (middle joint) coordinates to detect if fingers are extended
            index_pip = hand_landmarks.landmark[6]
            middle_pip = hand_landmarks.landmark[10]
            ring_pip = hand_landmarks.landmark[14]
            pinky_pip = hand_landmarks.landmark[18]
            
            # Get finger MCP (base joint) coordinates
            index_mcp = hand_landmarks.landmark[5]
            middle_mcp = hand_landmarks.landmark[9]
            ring_mcp = hand_landmarks.landmark[13]
            pinky_mcp = hand_landmarks.landmark[17]
            
            index_x = index_finger_tip.x
            index_y = index_finger_tip.y
            thumb_x = thumb_tip.x
            thumb_y = thumb_tip.y
            
            # Detect if fingers are extended (tip is higher than PIP joint)
            index_extended = index_finger_tip.y < index_pip.y
            middle_extended = middle_finger_tip.y < middle_pip.y
            ring_extended = hand_landmarks.landmark[16].y < ring_pip.y
            pinky_extended = hand_landmarks.landmark[20].y < pinky_pip.y
            
            # Check for two-finger scroll gesture (index and middle fingers up, others down)
            is_scroll_gesture = (index_extended and middle_extended and 
                               not ring_extended and not pinky_extended)
            
            if is_scroll_gesture:
                # Scroll mode - use average position of index and middle finger
                avg_y = (index_finger_tip.y + middle_finger_tip.y) / 2
                
                if prev_two_finger_y is not None and scroll_cooldown == 0:
                    movement = avg_y - prev_two_finger_y
                    
                    if movement < -scroll_threshold:  # Fingers moved up
                        pyautogui.scroll(5)  # Scroll up
                        cv2.putText(frame, "SCROLL UP", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 
                                   1, (0, 255, 255), 3)
                        scroll_cooldown = scroll_cooldown_frames
                    elif movement > scroll_threshold:  # Fingers moved down
                        pyautogui.scroll(-5)  # Scroll down
                        cv2.putText(frame, "SCROLL DOWN", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 
                                   1, (255, 0, 255), 3)
                        scroll_cooldown = scroll_cooldown_frames
                
                prev_two_finger_y = avg_y
                
                # Show scroll mode indicator
                cv2.putText(frame, "SCROLL MODE", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            else:
                # Normal mouse control mode
                prev_two_finger_y = None
                
                # Convert normalized coordinates to screen coordinates
                target_x = int(index_x * screen_width)
                target_y = int(index_y * screen_height)
                
                # Apply smoothing
                smooth_x = int(smooth_x * smoothing_factor + target_x * (1 - smoothing_factor))
                smooth_y = int(smooth_y * smoothing_factor + target_y * (1 - smoothing_factor))
                
                # Move mouse
                pyautogui.moveTo(smooth_x, smooth_y)
                
                # Calculate distance between index finger and thumb for click detection
                distance = np.sqrt((index_x - thumb_x)**2 + (index_y - thumb_y)**2)
                
                # Detect pinch gesture for clicking
                if distance < click_threshold and prev_distance >= click_threshold:
                    pyautogui.click()
                    cv2.putText(frame, "CLICK!", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 
                               1, (0, 255, 0), 3)
                
                prev_distance = distance
                
                # Display coordinates on frame
                cv2.putText(frame, f"Mouse: ({smooth_x}, {smooth_y})", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
                cv2.putText(frame, f"Distance: {distance:.3f}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
            
            # Decrease scroll cooldown
            if scroll_cooldown > 0:
                scroll_cooldown -= 1
    
    # Display the frame
    cv2.imshow('Hand Tracking Mouse Control', frame)
    
    # Break loop on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
hands.close()
print("Hand tracking stopped.")
