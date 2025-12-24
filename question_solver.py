import google.generativeai as genai
import os

# --- 1. CONFIGURE API KEY ---
# PASTE YOUR KEY HERE
genai.configure(api_key="YOUR_API_KEY_HERE")

# --- 2. CHECK AVAILABLE MODELS (This runs once when you start) ---
print("\n--- CHECKING AVAILABLE MODELS ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Found: {m.name}")
except Exception as e:
    print(f"Warning: Could not list models: {e}")
print("---------------------------------\n")

# --- 3. CONFIGURE MODEL ---
# We will use the one you said worked. 
# If this fails, look at the list printed above and change this name to match one of them.
model = genai.GenerativeModel('gemini-2.5-flash')

class Solver:
    def get_solution(self, question_text):
        if not question_text or question_text.isspace():
            return "No question was detected from the screen."

        print(f"Sending to Gemini API: '{question_text}'")

        try:
            prompt = f"Please provide a clear and concise answer to the following question: {question_text}"
            
            # We add a print here to prove we are trying to call Google
            print("... Contacting Google (Waiting for reply) ...")
            
            response = model.generate_content(prompt)
            
            print("✅ Gemini Reply Received!")
            return response.text

        except Exception as e:
            # THIS IS THE IMPORTANT PART
            # It will print the exact error instead of just freezing
            print(f"❌ API ERROR: {e}")
            return f"Error from Gemini: {e}"

if __name__ == "__main__":
    solver = Solver()
    print(solver.get_solution("Test question"))