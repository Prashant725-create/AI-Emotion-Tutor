import cv2
import time
from collections import deque
import interaction
import screen_capture
from emotion_detector import EmotionDetector
from question_solver import Solver

def main():
    # --- Initialization ---
    detector = EmotionDetector()
    solver = Solver()
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # --- New variables for more robust state tracking ---
    FRAME_WINDOW = 150  # Analyze emotion over the last 5 seconds (assuming 30fps)
    TRIGGER_THRESHOLD = 0.75  # 75% of the recent frames must not be 'happy'
    
    recent_emotions = deque(maxlen=FRAME_WINDOW)
    
    last_prompt_time = 0
    prompt_cooldown = 30  # Seconds to wait before showing another prompt

    print("Application started. Press 'q' in the video window to quit.")

    # --- Main Application Loop ---
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 1. Analyze the current frame for emotion
        processed_frame, dominant_emotion = detector.analyze_frame(frame)
        
        # Display the emotion on the video feed
        cv2.imshow('Emotion-Aware AI Tutor', processed_frame)
        
        # Add the latest emotion to our tracking window
        recent_emotions.append(dominant_emotion)

        # 2. Trigger Logic with Cumulative Check
        current_time = time.time()
        
        # Only check for a trigger if enough frames have been collected
        if len(recent_emotions) == FRAME_WINDOW:
            
            # --- MODIFIED LOGIC ---
            # Count how many times the emotion was NOT 'happy'
            happy_count = recent_emotions.count('happy')
            non_happy_count = FRAME_WINDOW - happy_count
            
            # Calculate the ratio of non-happy emotions
            ratio = non_happy_count / FRAME_WINDOW
            
            print(f"Non-Happy Ratio: {ratio:.2f}", end='\r')

            # Check if the ratio exceeds our threshold and if cooldown has passed
            if ratio > TRIGGER_THRESHOLD and (current_time - last_prompt_time > prompt_cooldown):
                last_prompt_time = current_time
                print(f"\nTrigger condition met: Non-Happy ratio at {ratio:.2f} for the last 5 seconds.")
                
                # Clear the recent emotions to prevent immediate re-triggering
                recent_emotions.clear() 
                
                if interaction.show_prompt(f"You seem to be concentrating. Do you want help with a question?"):
                    
                    question_text = screen_capture.capture_and_ocr()
                    
                    if question_text:
                        # Show a temporary "Thinking..." message
                        interaction.show_solution("Thinking... Please wait.")
                        solution = solver.get_solution(question_text)
                        interaction.show_solution(solution)
                    else:
                        interaction.show_solution("Could not extract any text from the selected area.")
                else:
                    print("User declined help. Resuming monitoring.")

        # Check for 'q' key to quit the application
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # --- Cleanup ---
    cap.release()
    cv2.destroyAllWindows()
    print("\nApplication closed.")

if __name__ == "__main__":
    main()

