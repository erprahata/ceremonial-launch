import cv2
import requests
import time
import mediapipe as mp

# --- RADAR DETEKSI ---
print("[DEBUG] Python membaca mediapipe dari:", mp.__file__)
# ---------------------

# 1. Konfigurasi MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

# 2. Setup URL Bridge Node.js
API_URL = "http://localhost:3000/api/trigger"
last_trigger_time = 0
cooldown = 5 

# 3. Buka Kamera
cap = cv2.VideoCapture(0)

print("[INFO] Memulai Mata AI RHTLABS...")

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            fingers_up = 0
            tip_ids = [8, 12, 16, 20] 
            
            for id in tip_ids:
                if hand_landmarks.landmark[id].y < hand_landmarks.landmark[id - 2].y:
                    fingers_up += 1
                    
            if fingers_up >= 4:
                cv2.putText(img, "LAUNCH GESTURE DETECTED!", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)
                
                current_time = time.time()
                if current_time - last_trigger_time > cooldown:
                    print("[!] Sinyal dikirim ke Node.js...")
                    try:
                        requests.post(API_URL, json={"action": "LAUNCH"})
                        last_trigger_time = current_time
                    except Exception as e:
                        pass

    cv2.imshow("RHTLABS - Operator Vision Matrix", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()