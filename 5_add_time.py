import json
import random

def add_time_dimension():
    input_file = r'premium-nomad-map\src\cafes_final.json'
    output_file = r'premium-nomad-map\src\cafes_time.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        cafes = json.load(f)

    print("⏱️ Injecting 4D Time Data into database...")

    # Realistic cafe behavior profiles
    profiles = [
        [9, 10, 11, 14, 15], # The Morning Rush + Post-Lunch
        [11, 12, 13, 14],    # The Lunch Crowd
        [15, 16, 17, 18, 19], # The Late Afternoon / Sunset Vibe
        [8, 9, 10, 16, 17],   # The Digital Nomad (Early start, late finish)
    ]

    for cafe in cafes:
        # Assign a random behavior profile to each cafe
        cafe['peak_hours'] = random.choice(profiles)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cafes, f, indent=2)
        
    print(f"🎉 4D Database ready! Saved to {output_file}.")

if __name__ == "__main__":
    add_time_dimension()