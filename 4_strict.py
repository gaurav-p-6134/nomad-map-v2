import json
import time
import requests

def clean_database():
    input_file = r'premium-nomad-map\src\cafes_v2.json'
    output_file = r'premium-nomad-map\src\cafes_final.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        cafes = json.load(f)

    print("🧹 Running Strict Geocoding (Dropping cafes without exact coordinates)...")
    
    strict_cafes = []
    headers = {'User-Agent': 'NomadMap-Strict/1.0'}

    for i, cafe in enumerate(cafes):
        name = cafe['name']
        location = cafe.get('location', 'Himachal Pradesh')
        
        print(f"[{i+1}/{len(cafes)}] Checking {name}...", end=" ")
        
        try:
            url = "https://nominatim.openstreetmap.org/search"
            res = requests.get(url, headers=headers, params={'q': f"{name}, {location}, India", 'format': 'json', 'limit': 1})
            
            data = res.json()
            if data:
                cafe['lat'] = float(data[0]['lat'])
                cafe['lng'] = float(data[0]['lon'])
                strict_cafes.append(cafe)
                print("✅ Kept")
            else:
                print("❌ Dropped (No exact match)")
            
            # Save incrementally
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(strict_cafes, f, indent=2)
                
            time.sleep(1.5)
        except Exception as e:
            print("❌ Error")
            time.sleep(2)
            
    print(f"\n🎉 Clean Database ready! {len(strict_cafes)} perfectly mapped cafes saved to {output_file}.")

if __name__ == "__main__":
    clean_database()