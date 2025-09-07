import cv2
import mediapipe as mp
import math
import serial
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

# Open webcam
cap = cv2.VideoCapture(0)

# Establish serial connection to Arduino
arduino = serial.Serial('COM3', 9600)  # Change 'COM3' to the appropriate port
time.sleep(2)  # Allow Arduino to initialize

print("Press 'q' to exit the program.")

def calculate_angle(p1, p2, p3):
    """Calculate the angle between three points using the dot product formula."""
    v1 = (p1[0] - p2[0], p1[1] - p2[1])
    v2 = (p1[0] - p3[0], p1[1] - p3[1])
    dot_product = v1[0] * v2[0] + v1[1] * v2[1]
    magnitude_v1 = math.sqrt(v1[0]**2 + v1[1]**2)
    magnitude_v2 = math.sqrt(v2[0]**2 + v2[1]**2)
    angle_rad = math.acos(dot_product / (magnitude_v1 * magnitude_v2))
    return math.degrees(angle_rad)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Ignoring empty camera frame.")
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
            thumb_MCP = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_MCP]
            index_MCP = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_MCP]

            h, w, _ = frame.shape
            thumb_tip_coords = (int(thumb_tip.x * w), int(thumb_tip.y * h))
            index_tip_coords = (int(index_tip.x * w), int(index_tip.y * h))
            thumb_MCP_coords = (int(thumb_MCP.x * w), int(thumb_MCP.y * h))
            index_MCP_coords = (int(index_MCP.x * w), int(index_MCP.y * h))

            mid_point = ((thumb_MCP_coords[0] + index_MCP_coords[0]) / 2, (thumb_MCP_coords[1] + index_MCP_coords[1]) / 2)
            mid_point = (int(mid_point[0]), int(mid_point[1]))

            angle = calculate_angle(mid_point, thumb_tip_coords, index_tip_coords)

            # Draw circles on the key points (thumb MCP, thumb tip, index tip)
            cv2.circle(frame, thumb_MCP_coords, 5, (0, 255, 0), -1)  # Thumb MCP (green)
            cv2.circle(frame, thumb_tip_coords, 5, (0, 0, 255), -1)  # Thumb tip (red)
            cv2.circle(frame, index_tip_coords, 5, (255, 0, 0), -1)  # Index tip (blue)
            cv2.circle(frame,mid_point, 5, (255, 255, 255), -1)  # mid point (black)
            cv2.circle(frame, index_MCP_coords, 5, (0, 0, 0), -1)  # Index mcp (white)

            # Draw lines between the key points
            cv2.line(frame,mid_point, thumb_tip_coords, (0, 255, 0), 2)  # Line from thumb MCP to thumb tip
            cv2.line(frame,mid_point, index_tip_coords, (255, 0, 0), 2)  # Line from thumb tip to index tip
            cv2.line(frame, thumb_MCP_coords, index_MCP_coords, (255, 100, 150), 2)

            cv2.putText(frame, f'Angle: {int(angle)} degrees', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            arduino.write(f"{int(angle)}\n".encode())  # Send angle to Arduino

    cv2.imshow("MediaPipe Hands with Angle", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()
