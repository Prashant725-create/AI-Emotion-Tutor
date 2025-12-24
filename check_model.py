# check_models.py
import google.generativeai as genai
import os

# Make sure to set your GOOGLE_API_KEY environment variable first
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
except KeyError:
    print("API Key not found. Please set the GOOGLE_API_KEY environment variable.")
    exit()

print("Fetching available models for your API key...")

# List all models and check which ones support the 'generateContent' method
for model in genai.list_models():
  if 'generateContent' in model.supported_generation_methods:
    print(model.name)