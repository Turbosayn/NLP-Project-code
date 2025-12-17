# vision_module.py
import cv2
from ultralytics import YOLO
import numpy as np
from collections import deque, defaultdict

# --- CONFIGURATION ---
try:
    model = YOLO('yolov8n.pt') 
    print("VisionModule: YOLOv8 model loaded successfully.")
except Exception as e:
    print(f"VisionModule: CRITICAL ERROR - Could not load YOLOv8 model. Error: {e}")
    model = None

# --- NEW: Helper function to find the dominant color of a player's jersey ---
def get_dominant_color(frame, box):
    """
    Finds the dominant color in the upper-middle part of a bounding box (the torso).
    """
    try:
        x1, y1, x2, y2 = map(int, box)
        # Crop to the player's torso to avoid noise from grass, hair, shorts, etc.
        torso_y1 = y1 + int((y2 - y1) * 0.1) # 10% from the top
        torso_y2 = y1 + int((y2 - y1) * 0.5) # 50% from the top (chest area)
        torso_x1 = x1 + int((x2 - x1) * 0.2) # 20% from the left
        torso_x2 = x2 - int((x2 - x1) * 0.2) # 20% from the right

        torso = frame[torso_y1:torso_y2, torso_x1:torso_x2]
        
        if torso.size == 0:
            return None

        # Reshape to a list of pixels and convert to float
        pixels = torso.reshape(-1, 3).astype(np.float32)
        
        # Use K-Means clustering to find the dominant color
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        _, labels, centers = cv2.kmeans(pixels, 1, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        return tuple(map(int, centers[0]))
    except Exception as e:
        print(f"Color detection error: {e}")
        return None

# --- NEW: Helper function to calculate distance between two colors ---
def color_distance(c1, c2):
    return sum((a - b) ** 2 for a, b in zip(c1, c2)) ** 0.5

# --- THE MAIN DETECTION FUNCTION (COMPLETELY REVAMPED) ---
def detect_event_from_clip_real(video_path: str) -> dict:
    if not model:
        return {"event": "Vision model not loaded", "player_id": "none"}
        
    print(f"VisionModule: Analyzing video with advanced interaction logic at '{video_path}'...")
    cap = cv2.VideoCapture(video_path)
    
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    
    # Define goal zones as the far 15% of each side of the screen
    left_goal_zone = (0, frame_width * 0.15)
    right_goal_zone = (frame_width * 0.85, frame_width)
    
    timeline = [] # A list to store all detected interactions
    player_data = {} # Dictionary to store player ID and their dominant color

    frame_number = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process every 4th frame
        if frame_number % 4 != 0:
            frame_number += 1
            continue

        results = model(frame, verbose=False)
        
        ball_box = None
        current_players = {} # Players detected in this frame
        
        # '32' is 'sports ball', '0' is 'person'
        for r in results:
            for box in r.boxes:
                if box.id is not None: # Use YOLOv8's built-in tracker
                    obj_id = int(box.id.item())
                    coords = box.xyxy[0].tolist()
                    
                    if box.cls == 32: # Ball
                        ball_box = {'id': 'ball', 'box': coords}
                    elif box.cls == 0: # Person
                        if obj_id not in player_data: # New player detected
                            color = get_dominant_color(frame, coords)
                            if color:
                                player_data[obj_id] = {'color': color}
                        
                        if obj_id in player_data:
                            current_players[obj_id] = {'box': coords, 'color': player_data[obj_id]['color']}

        # --- Logic to detect interactions within this frame ---
        if ball_box:
            ball_center_x = (ball_box['box'][0] + ball_box['box'][2]) / 2
            ball_center_y = (ball_box['box'][1] + ball_box['box'][3]) / 2

            for p_id, p_info in current_players.items():
                player_center_x = (p_info['box'][0] + p_info['box'][2]) / 2
                dist = abs(player_center_x - ball_center_x)
                
                # If player is very close to the ball, it's a "touch"
                if dist < 60:
                    timeline.append({
                        'frame': frame_number, 
                        'type': 'TOUCH', 
                        'player_id': p_id,
                        'player_color': p_info['color'],
                        'ball_pos': (ball_center_x, ball_center_y)
                    })

        frame_number += 1
    cap.release()

    # --- POST-PROCESSING: Analyze the timeline to determine the final event ---
    if not timeline:
        print("VisionModule: No player-ball interactions detected.")
        return {"event": "Action", "player_id": "none"}

    # We will analyze the sequence of touches
    final_event = "Possession" # A better default
    for i in range(len(timeline) - 1):
        event1 = timeline[i]
        event2 = timeline[i+1]

        # Check for a Pass or Intercept
        if event1['type'] == 'TOUCH' and event2['type'] == 'TOUCH' and event1['player_id'] != event2['player_id']:
            kicker = event1
            receiver = event2
            
            distance = ((kicker['ball_pos'][0] - receiver['ball_pos'][0])**2 + (kicker['ball_pos'][1] - receiver['ball_pos'][1])**2)**0.5
            
            # Check if jerseys are the same team (color distance is small)
            if color_distance(kicker['player_color'], receiver['player_color']) < 100:
                if distance > 250: # Long pass
                    final_event = "Cross"
                else: # Short pass
                    final_event = "Pass"
            else: # Different teams
                final_event = "Intercept"
            break # Found our key event

    # If the last touch sends the ball towards a goal, it's a shot
    last_touch = timeline[-1]
    if last_touch['ball_pos'][0] < left_goal_zone[1] or last_touch['ball_pos'][0] > right_goal_zone[0]:
        final_event = "Shot"

    print(f"VisionModule: Final detected event from interaction analysis: '{final_event}'")
    return {"event": final_event, "player_id": "player456"}