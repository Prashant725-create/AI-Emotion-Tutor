import cv2
from deepface import DeepFace

class EmotionDetector:
    def __init__(self):
        """
        Initializes the face detector from OpenCV.
        This is done once to avoid reloading the model on every frame.
        """
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    def analyze_frame(self, frame):
        """
        Analyzes a single video frame to detect faces and their dominant emotion.
        Args:
            frame: The video frame (as a NumPy array) from the webcam.
        Returns:
            A tuple containing:
            - The original frame with rectangles and emotion labels drawn on it.
            - The dominant emotion detected (as a string, e.g., 'happy', 'sad').
        """
        # Default emotion if no face is found
        dominant_emotion = "neutral"
        
        try:
            # DeepFace works with RGB images, but face detection can work on grayscale
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces in the frame
            faces = self.face_cascade.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

            for (x, y, w, h) in faces:
                # Crop the face from the frame
                face_roi = frame[y:y+h, x:x+w]
                
                # Analyze the cropped face for emotion using DeepFace
                # enforce_detection=False prevents DeepFace from running its own face detector again
                analysis = DeepFace.analyze(face_roi, actions=['emotion'], enforce_detection=False)
                
                # The result from DeepFace is a list of dictionaries
                dominant_emotion = analysis[0]['dominant_emotion']
                
                # Draw a rectangle around the detected face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                # Put the emotion text above the rectangle
                cv2.putText(frame, dominant_emotion, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        except Exception as e:
            # If DeepFace fails to find an emotion (e.g., face is unclear), we default to neutral
            # This also handles frames where no face is detected by the cascade
            dominant_emotion = "neutral"

        return frame, dominant_emotion
    
