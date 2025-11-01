import serial
import time
import cv2
# Try connecting to Arduino
try:
    arduino = serial.Serial('COM10', 9600, timeout=1)
    time.sleep(2)
    print(":white_check_mark: Connected to Arduino on COM3")
except:
    arduino = None
    print(":warning: Arduino not connected! Running in simulation mode.")
# Load face detection model
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Could not open webcam.")
frame_center_x = int(cap.get(3) / 2)
center_tolerance = 60  # pixels around center considered "still"
current_dir = 'S'  # current direction sent to Arduino
print(":movie_camera: Tracking started. Press 'q' to quit.")
try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)
        if len(faces) > 0:
            # Select largest face
            x, y, w, h = max(faces, key=lambda b: b[2]*b[3])
            face_center_x = x + w // 2
            # Draw rectangle and center
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.circle(frame, (face_center_x, y + h // 2), 4, (0, 255, 255), -1)
            # Determine direction
            if face_center_x < frame_center_x - center_tolerance:
                new_dir = 'L'
                label = "LEFT"
            elif face_center_x > frame_center_x + center_tolerance:
                new_dir = 'R'
                label = "RIGHT"
            else:
                new_dir = 'S'
                label = "CENTERED"
            # Send only if changed
            if new_dir != current_dir:
                current_dir = new_dir
                if arduino:
                    arduino.write(current_dir.encode())
                    print(f":arrow_right: Sent to Arduino: {label}")
            cv2.putText(frame, label, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        else:
            # No face detected → stop motor
            if current_dir != 'S':
                current_dir = 'S'
                if arduino:
                    arduino.write(b'S')
                    print(":octagonal_sign: No face detected — motor stopped")
            cv2.putText(frame, "No Face", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 120, 255), 2)
        # Draw center line
        cv2.line(frame, (frame_center_x, 0), (frame_center_x, frame.shape[0]), (255, 255, 255), 1)
        cv2.imshow("Face Direction Tracker", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    cap.release()
    cv2.destroyAllWindows()
    if arduino:
        arduino.close()