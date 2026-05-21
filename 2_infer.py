import json
import time
from groq import Groq

# Setup your Groq API Key
client = Groq(api_key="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")

def run_inference():
    input_file = r'premium-nomad-map\src\cafes_raw.json'
    output_file = r'premium-nomad-map\src\cafes_v2.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        cafes = json.load(f)

    print(f"🧠 Starting Phase 2 AI Inference using Groq (Llama 3) for {len(cafes)} cafes...")

    processed_cafes = []

    for i, cafe in enumerate(cafes):
        name = cafe['name']
        reviews = cafe.get('raw_reviews', [])

        print(f"\n[{i+1}/{len(cafes)}] Analyzing reviews for: {name}...")

        if not reviews:
            continue

        # We must explicitly tell Groq to output JSON in the system prompt
        prompt = f"""
        You are a data extraction assistant. Analyze these Google Maps reviews for a cafe named '{name}'.
        Determine the following for digital nomads working from laptops:
        1. laptop_friendly: (Yes, Tolerated, No, or Unknown)
        2. noise_level: (Quiet, Moderate, Loud, or Unknown)
        3. ergonomics: (Good, Floor Seating, or Unknown)

        Reviews:
        {json.dumps(reviews)}

        Respond strictly in valid JSON format using exactly these keys: "laptop_friendly", "noise_level", "ergonomics".
        """

        success = False
        while not success:
            try:
                chat_completion = client.chat.completions.create(
                    messages=[
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                    model="llama-3.1-8b-instant",
                    response_format={"type": "json_object"}, # Forces perfect JSON
                )
                
                clean_json = chat_completion.choices[0].message.content
                ai_data = json.loads(clean_json)

                cafe.update(ai_data)
                del cafe['raw_reviews']
                
                processed_cafes.append(cafe)
                print(f"✅ AI Result: {ai_data}")

                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(processed_cafes, f, indent=2)

                # Groq Free Tier allows 30 requests per minute, so 2 seconds is plenty!
                print("⏳ Sleeping 2 seconds...")
                time.sleep(2) 
                
                success = True 

            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg:
                    print("⚠️ Groq Rate Limit Hit! Sleeping for 60 seconds...")
                    time.sleep(60)
                else:
                    print(f"❌ Error for {name}: {e}")
                    break 

    print(f"\n🎉 Inference Complete! Your V2 Database is ready at {output_file}.")

if __name__ == "__main__":
    run_inference()