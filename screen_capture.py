import tkinter as tk
from PIL import ImageGrab, Image
import pytesseract
import cv2
import numpy as np
import os
import ctypes # Import the ctypes library

# --- DPI AWARENESS FIX FOR WINDOWS ---
# This forces the application to use true screen coordinates, fixing the capture offset.
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception as e:
    print(f"Could not set DPI awareness (this is normal on non-Windows OS): {e}")
# ------------------------------------

# --- 1. CRITICAL: VERIFY YOUR TESSERACT PATH ---
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if not os.path.exists(TESSERACT_PATH):
    print("="*80)
    print("ERROR: Tesseract executable not found. Please update the TESSERACT_PATH")
    print("in the screen_capture.py file with your correct installation path.")
    print("="*80)
    exit()
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
# ----------------------------------------------------


def preprocess_for_ocr(image):
    """Applies preprocessing to an image to improve OCR accuracy."""
    try:
        img_np = np.array(image)
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY) # Use RGB2GRAY for PIL images

        scale_factor = 2.5
        width = int(gray.shape[1] * scale_factor)
        height = int(gray.shape[0] * scale_factor)
        
        if width == 0 or height == 0: return None
        
        resized = cv2.resize(gray, (width, height), interpolation=cv2.INTER_CUBIC)
        _, processed_image = cv2.threshold(resized, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return processed_image
    except Exception as e:
        print(f"Error during image preprocessing: {e}")
        return None

class ScreenSelector:
    """Creates a transparent overlay for selecting a screen region."""
    def __init__(self):
        self.root = tk.Tk()
        self.root.attributes("-alpha", 0.3)
        self.root.attributes("-fullscreen", True)
        self.root.wait_visibility(self.root)
        
        self.canvas = tk.Canvas(self.root, cursor="cross", bg="gray")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.start_x, self.start_y = 0, 0
        self.rect = None
        self.bbox = None

        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)

    def on_button_press(self, event):
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        if not self.rect:
            self.rect = self.canvas.create_rectangle(0, 0, 1, 1, outline='#03a9f4', width=3)

    def on_mouse_drag(self, event):
        cur_x, cur_y = (self.canvas.canvasx(event.x), self.canvas.canvasy(event.y))
        self.canvas.coords(self.rect, self.start_x, self.start_y, cur_x, cur_y)

    def on_button_release(self, event):
        x1 = int(min(self.start_x, event.x))
        y1 = int(min(self.start_y, event.y))
        x2 = int(max(self.start_x, event.x))
        y2 = int(max(self.start_y, event.y))
        self.bbox = (x1, y1, x2, y2)
        self.root.quit()

    def run(self):
        self.root.mainloop()
        self.root.destroy()
        return self.bbox

def capture_and_ocr():
    """Main function to orchestrate screen capture and OCR."""
    try:
        selector = ScreenSelector()
        bbox = selector.run()

        if not bbox or (bbox[2] - bbox[0]) == 0 or (bbox[3] - bbox[1]) == 0:
            return "No area was selected."

        # Use Pillow's ImageGrab for a more reliable capture
        screenshot = ImageGrab.grab(bbox=bbox)

        # --- MANDATORY DEBUGGING STEP 1: Show the raw captured image ---
        # This will immediately show you if the crop is correct.
        raw_img_cv = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        cv2.imshow("1. Raw Captured Image - Press 'q' to continue", raw_img_cv)
        if cv2.waitKey(0) & 0xFF == ord('q'):
            cv2.destroyAllWindows()
        # -------------------------------------------------------------

        processed_image = preprocess_for_ocr(screenshot)
        if processed_image is None:
            return "Error processing captured image."

        # --- MANDATORY DEBUGGING STEP 2: Show the final image sent to OCR ---
        cv2.imshow("2. Final Image for OCR - Press 'q' to continue", processed_image)
        if cv2.waitKey(0) & 0xFF == ord('q'):
            cv2.destroyAllWindows()
        # -----------------------------------------------------------------

        custom_config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(processed_image, config=custom_config)
        
        print("Extracted Text:", text.strip())
        return text.strip() if text else "No text was extracted from the selected area."

    except Exception as e:
        print(f"A critical error occurred in capture_and_ocr: {e}")
        return "An error occurred during the screen capture process."


def extract_text_from_bytes(image_bytes):
    """
    New function for the Server:
    Accepts raw image data (bytes), converts it for OpenCV, and runs OCR.
    """
    try:
        # 1. Convert bytes to a numpy array (image)
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            return "Error: Could not decode image."

        # 2. Preprocess (Reuse your existing function!)
        processed_image = preprocess_for_ocr(image)
        
        if processed_image is None:
            return "Error: Image preprocessing failed."

        # 3. Run Tesseract
        custom_config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(processed_image, config=custom_config)
        
        return text.strip() if text else "No text found."

    except Exception as e:
        print(f"Server OCR Error: {e}")
        return f"Error processing image: {str(e)}"

if __name__ == "__main__":
    print("Running screen capture in standalone mode. Select an area on screen.")
    extracted_text = capture_and_ocr()
    print("\n--- OCR Result ---")
    print(extracted_text)

