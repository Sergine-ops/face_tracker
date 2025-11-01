import cv2
import time
import math

# ===== PERSONALIZED CONFIGURATION =====
AVERAGE_FACE_WIDTH = 16.0        # Typical face width in centimeters
CAMERA_FOCAL_LENGTH = 650.0      # Camera focal length in pixels
DISTANCE_SMOOTHING = 0.4         # Smoothing factor for stable readings
MIN_SAFE_DISTANCE = 40           # Minimum safe distance threshold
# ======================================

# Initialize face detection and camera
face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
video_stream = cv2.VideoCapture(0)

# Tracking state variables
previous_position = None
last_update_time = time.time()
movement_status = "Centered"
velocity_px = 0.0
velocity_cm = 0.0
filtered_distance = None

print("[SYSTEM] Horizontal Face Tracker Activated - Press 'q' to terminate")

def calculate_proximity(face_width_pixels, focal_length):
    """Compute distance to face using camera geometry"""
    if face_width_pixels <= 0:
        return 0
    return (AVERAGE_FACE_WIDTH * focal_length) / face_width_pixels

def analyze_horizontal_movement(current_pos, previous_pos, time_interval):
    """Determine horizontal movement direction and speed"""
    if not previous_pos:
        return "Centered", 0, 0
    
    delta_x = current_pos[0] - previous_pos[0]
    
    # Horizontal movement analysis only
    movement = "Centered"
    if abs(delta_x) > 3:  # Movement threshold
        movement = "Moving Right" if delta_x > 0 else "Moving Left"
    
    # Speed calculation using only horizontal movement
    movement_magnitude = abs(delta_x)
    speed_pixels = movement_magnitude / time_interval
    
    return movement, speed_pixels, movement_magnitude

# Main processing loop
while True:
    success, image_frame = video_stream.read()
    if not success:
        print("[ERROR] Cannot access camera feed")
        break

    # Convert to grayscale for processing
    gray_frame = cv2.cvtColor(image_frame, cv2.COLOR_BGR2GRAY)
    detected_faces = face_detector.detectMultiScale(gray_frame, scaleFactor=1.3, minNeighbors=5)

    # Find the most prominent face
    main_face = None
    largest_area = 0
    for (fx, fy, fw, fh) in detected_faces:
        area = fw * fh
        if area > largest_area:
            largest_area = area
            main_face = (fx, fy, fw, fh)

    # Process detected face
    if main_face:
        fx, fy, fw, fh = main_face
        center_x, center_y = fx + fw // 2, fy + fh // 2

        # Visual markers for face
        cv2.rectangle(image_frame, (fx, fy), (fx + fw, fy + fh), (0, 255, 0), 2)
        cv2.circle(image_frame, (center_x, center_y), 5, (255, 100, 0), -1)
        
        # Add horizontal guide line
        frame_height, frame_width = image_frame.shape[:2]
        center_frame = (frame_width // 2, frame_height // 2)
        
        # Horizontal line only (no vertical)
        cv2.line(image_frame, (0, center_frame[1]), (frame_width, center_frame[1]), 
                (0, 255, 255), 2)
        cv2.circle(image_frame, center_frame, 8, (0, 255, 255), 2)

        # Horizontal movement analysis only
        current_time = time.time()
        time_difference = current_time - last_update_time
        
        movement_status, velocity_px, move_distance = analyze_horizontal_movement(
            (center_x, center_y), previous_position, time_difference
        )
        
        previous_position = (center_x, center_y)
        last_update_time = current_time

        # Distance calculation with smoothing
        current_distance = calculate_proximity(fw, CAMERA_FOCAL_LENGTH)
        
        if filtered_distance is None:
            filtered_distance = current_distance
        else:
            filtered_distance = (DISTANCE_SMOOTHING * current_distance + 
                               (1 - DISTANCE_SMOOTHING) * filtered_distance)

        # Convert speed to real-world units
        cm_per_pixel = AVERAGE_FACE_WIDTH / fw
        velocity_cm = velocity_px * cm_per_pixel

        # Display information overlay
        info_lines = [
            f"Horizontal: {movement_status}",
            f"Speed: {velocity_cm:.1f} cm/s",
            f"Distance: {filtered_distance:.0f} cm",
            f"X-Position: {center_x}"
        ]
        
        for i, line in enumerate(info_lines):
            y_position = 35 + i * 30
            color = (255, 255, 255) if i < 3 else (200, 200, 200)
            font_scale = 0.7 if i < 3 else 0.6
            cv2.putText(image_frame, line, (15, y_position),
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, 2)

        # Safety warning
        if filtered_distance < MIN_SAFE_DISTANCE:
            cv2.putText(image_frame, "MAINTAIN SAFE DISTANCE!", (15, 155),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)
            cv2.rectangle(image_frame, (fx, fy), (fx + fw, fy + fh), (0, 0, 255), 3)

    else:
        # No face detected
        cv2.putText(image_frame, "Searching for face...", (15, 35),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 100, 255), 2)

    # Display the processed frame
    cv2.imshow("Horizontal Face Tracking System", image_frame)

    # Exit on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("[SYSTEM] Shutting down tracking system")
        break

# Cleanup resources
video_stream.release()
cv2.destroyAllWindows()