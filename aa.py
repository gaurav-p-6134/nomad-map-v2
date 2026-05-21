import google.generativeai as genai

# Replace with your actual API key from Google AI Studio
genai.configure(api_key="AIzaSyA46TB5ecSq8t3yXCAe3zwL5mid-v_KCg8")

print("Available Models for Text Generation:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)