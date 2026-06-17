import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False, 
    max_num_faces=1, 
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def process_video(video_path):
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    # Metrics for timed phases
    p1_eye_contact_frames = 0  # 0-20s (Social)
    p1_total_frames = 0
    
    p2_iris_x_positions = []   # 20-30s (Object Tracking)
    p2_total_frames = 0
    
    p3_motion_intensity = []   # 30-60s (Stimming/Play)
    p3_total_frames = 0

    face_detected_total = 0
    prev_frame_gray = None

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        frame_id = cap.get(cv2.CAP_PROP_POS_FRAMES)
        timestamp = frame_id / fps
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        
        # --- PHASE 1: Social Response (0-20s) ---
        if 0 <= timestamp <= 20:
            p1_total_frames += 1
            if results.multi_face_landmarks:
                face_detected_total += 1
                landmarks = results.multi_face_landmarks[0].landmark
                # Check if eyes are looking at camera center 
                if 0.45 < landmarks[468].x < 0.55:
                    p1_eye_contact_frames += 1

        # --- PHASE 2: Object Tracking (20-30s) ---
        # Logic: Parent moves object L->R, child's eyes move R->L (camera view)
        elif 20 < timestamp <= 30:
            p2_total_frames += 1
            if results.multi_face_landmarks:
                face_detected_total += 1
                landmarks = results.multi_face_landmarks[0].landmark
                # Record iris X coordinate relative to the face mesh center
                # This measures movement within the eye sockets
                p2_iris_x_positions.append(landmarks[468].x)

        # --- PHASE 3: Behavioral/Mimicry (30-60s) ---
        elif timestamp > 30:
            p3_total_frames += 1
            if results.multi_face_landmarks:
                face_detected_total += 1
            
            # Motion differencing 
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.GaussianBlur(gray, (21, 21), 0)
            if prev_frame_gray is not None:
                delta = cv2.absdiff(prev_frame_gray, gray)
                thresh = cv2.threshold(delta, 25, 255, cv2.THRESH_BINARY)[1]
                motion_ratio = np.sum(thresh) / thresh.size
                p3_motion_intensity.append(motion_ratio)
            prev_frame_gray = gray

    cap.release()

    # --- NORMALIZE SCORES ---
    
    # 1. Social Eye Contact (Phase 1 Only) 
    eye_contact_ratio = (p1_eye_contact_frames / p1_total_frames) if p1_total_frames > 0 else 0.5

    # 2. Focus/Tracking Score (Phase 2 Only)
    # Check if irises moved across the face horizontally
    if len(p2_iris_x_positions) > 10:
        # Calculate the range of movement (Peak-to-Peak)
        tracking_range = np.ptp(p2_iris_x_positions) 
        # Normalize: a range of 0.2 (20% of face width) is a perfect 1.0
        attention_level = min(tracking_range * 5.0, 1.0)
    else:
        attention_level = 0.0

    # 3. Refined Movement Score (Phase 3 Only) 
    if p3_motion_intensity:
        avg_motion = np.mean(p3_motion_intensity)
        movement_score = min(avg_motion * 15, 1.0) 
    else:
        movement_score = 0.0

    face_presence_ratio = face_detected_total / total_frames if total_frames > 0 else 0

    return [
        round(eye_contact_ratio, 3),   # Metric 1: Social Gaze 
        round(movement_score, 3),      # Metric 2: Repetitive Motion 
        round(face_presence_ratio, 3), # Metric 3: Video Quality 
        round(attention_level, 3)      # Metric 4: Object Tracking Focus 
    ]