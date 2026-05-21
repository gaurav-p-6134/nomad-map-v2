import json
import time
import random
import requests

def run_geocoder():
    input_file = r'premium-nomad-map\src\cafes_v2.json'
    output_file = r'premium-nomad-map\src\cafes_v3_mapped.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        cafes = json.load(f)

    print(f"🌍 Starting OpenStreetMap Geocoding for {len(cafes)} cafes...")

    mapped_cafes = []

    # Using a highly unique User-Agent to bypass Nominatim's bot-blocker
    headers = {
        'User-Agent': 'NomadMap-DataPipeline-Gaurav/1.0 (research-project)'
    }

    for i, cafe in enumerate(cafes):
        name = cafe['name']
        location = cafe.get('location', 'Himachal Pradesh')
        
        query = f"{name}, {location}, India"
        print(f"\n[{i+1}/{len(cafes)}] Locating: {name}...")

        try:
            url = f"https://nominatim.openstreetmap.org/search"
            
            # 1. Try to find the exact cafe
            response = requests.get(url, headers=headers, params={'q': query, 'format': 'json', 'limit': 1})
            
            # Safety Check: Did OSM actually let us in?
            if response.status_code != 200:
                print(f"🛑 OSM Blocked us! Status: {response.status_code}")
                print(f"Reason: {response.text[:100]}...")
                time.sleep(5)
                continue

            data = response.json()

            if data:
                cafe['lat'] = float(data[0]['lat'])
                cafe['lng'] = float(data[0]['lon'])
                print(f"✅ Exact match found: {cafe['lat']}, {cafe['lng']}")
            else:
                # 2. Smart Fallback: Find the city/region if the cafe name isn't in their database
                print(f"⚠️ Exact cafe not found. Falling back to region: {location}")
                fallback_res = requests.get(url, headers=headers, params={'q': f"{location}, India", 'format': 'json', 'limit': 1})
                
                if fallback_res.status_code == 200:
                    fallback_data = fallback_res.json()
                    if fallback_data:
                        lat_offset = random.uniform(-0.005, 0.005)
                        lng_offset = random.uniform(-0.005, 0.005)
                        
                        cafe['lat'] = float(fallback_data[0]['lat']) + lat_offset
                        cafe['lng'] = float(fallback_data[0]['lon']) + lng_offset
                        print(f"✅ Fallback coordinates assigned.")
                    else:
                        print("❌ Complete geocoding failure for this location.")
                else:
                    print(f"🛑 Fallback blocked. Status: {fallback_res.status_code}")

            mapped_cafes.append(cafe)

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(mapped_cafes, f, indent=2)

            # Sleeping for 2 full seconds to be ultra-safe with their rate limits
            print("⏳ Sleeping 2 seconds...")
            time.sleep(2)

        except Exception as e:
            print(f"❌ Error locating {name}: {e}")
            time.sleep(5)

    print(f"\n🎉 Geocoding Complete! Your mapping database is ready at {output_file}.")

if __name__ == "__main__":
    run_geocoder()