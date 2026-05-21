import google.generativeai as genai
import typing_extensions as typing
import json

# 1. Authenticate
genai.configure(api_key="AIzaSyAzCO-dpZDylCa0I5X7pcQ8Y3bACf2gmog")

# 2. Define the exact JSON structure your React app needs
class CafeInsights(typing.TypedDict):
    noise_level: str
    ergonomics: str
    laptop_friendly: str

# 3. Initialize our chosen Flash model
model = genai.GenerativeModel("models/gemini-2.5-flash")

# 4. A mock set of reviews for a fake cafe
sample_reviews = """
"Great coffee but the music was blasting so loud I couldn't hear my thoughts during my standup. 
There are a few proper desks in the back corner which is nice, but mostly it's just low floor cushions. 
The staff is friendly but they do have a strict sign saying 'No Laptops on Weekends or after 5 PM'."
"""

prompt = f"""
You are a strict data extraction pipeline analyzing cafe reviews for digital nomads. 
Extract the infrastructure details based on the provided text.

Rules for extraction:
- "noise_level": strictly 'Quiet', 'Moderate', 'Loud', or 'Unknown'
- "ergonomics": strictly 'Good', 'Poor', or 'Unknown'
- "laptop_friendly": strictly 'Yes', 'Tolerated', 'No', or 'Unknown'

Reviews:
{sample_reviews}
"""

print("Extracting insights...")

# 5. Execute the prompt with strict JSON rules
result = model.generate_content(
    prompt,
    generation_config=genai.GenerationConfig(
        response_mime_type="application/json",
        response_schema=CafeInsights,
        temperature=0.1, # Low temperature keeps it factual and reduces hallucinations
    ),
)

print("\n--- Output for React App ---")
print(result.text)