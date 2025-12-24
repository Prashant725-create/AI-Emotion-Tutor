from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import screen_capture
from question_solver import Solver

app = FastAPI()

# --- CORS CONFIGURATION ---
# This allows future Chrome Extension to talk to this server.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the Gemini Solver
solver = Solver()

@app.get("/")
def home():
    return {"status": "Online", "message": "AI Tutor Backend is running"}

@app.post("/solve-image")
async def solve_image(file: UploadFile = File(...)):
    """
    Receives an image file, runs OCR, and asks Gemini.
    """
    try:
        # 1. Read the uploaded image bytes
        image_bytes = await file.read()
        
        # 2. Run OCR (using the function we just added)
        print("Processing image for OCR...")
        extracted_text = screen_capture.extract_text_from_bytes(image_bytes)
        print(f"Extracted Text: {extracted_text}")

        # 3. Validation
        if not extracted_text or "Error" in extracted_text or extracted_text.isspace():
            return {
                "success": False, 
                "text_detected": extracted_text, 
                "solution": "Could not read text clearly from the image."
            }

        # 4. Ask Gemini
        print("Sending to Gemini...")
        solution = solver.get_solution(extracted_text)
        
        return {
            "success": True,
            "text_detected": extracted_text,
            "solution": solution
        }

    except Exception as e:
        print(f"Server Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

