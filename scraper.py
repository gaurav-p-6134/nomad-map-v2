import requests
import polars as pl
import time

hubs = [
    {"hub_name": "Dharamkot", "lat": 32.2514, "lon": 76.3286, "radius": 2000},
    {"hub_name": "Old Manali", "lat": 32.2530, "lon": 77.1748, "radius": 2000},
    {"hub_name": "Bir Billing", "lat": 32.0465, "lon": 76.7135, "radius": 3000},
    {"hub_name": "Landour", "lat": 30.4626, "lon": 78.0934, "radius": 2000},
    {"hub_name": "Tapovan", "lat": 30.1299, "lon": 78.3242, "radius": 2000}
]

# Switched to HTTPS
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
extracted_data = []

print("Initiating automated data extraction via Overpass API...")

for hub in hubs:
    print(f"Scraping cafes around {hub['hub_name']}...")
    
    query = f"""
    [out:json];
    node["amenity"="cafe"](around:{hub['radius']},{hub['lat']},{hub['lon']});
    out;
    """
    
    # Adding a User-Agent to prevent getting blocked by the API
    headers = {
        'User-Agent': 'NomadMountainMapGenerator/1.0 (Data extraction for mapping)'
    }
    
    response = requests.get(OVERPASS_URL, params={'data': query}, headers=headers)
    
    # Error handling: check if the server is actually happy before parsing
    if response.status_code != 200:
        print(f"  -> Error {response.status_code} on {hub['hub_name']}. Skipping.")
        continue
        
    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError:
        print(f"  -> Failed to parse JSON on {hub['hub_name']}. Server returned HTML. Skipping.")
        continue
        
    for element in data.get('elements', []):
        tags = element.get('tags', {})
        name = tags.get('name', 'Unnamed Cafe')
        
        if name != 'Unnamed Cafe':
            extracted_data.append({
                "hub": hub["hub_name"],
                "name": name,
                "latitude": element["lat"],
                "longitude": element["lon"],
                "has_wifi": tags.get("internet_access", "unknown"),
                "outdoor_seating": tags.get("outdoor_seating", "unknown")
            })
    
    # Increased sleep time to respect rate limits
    time.sleep(2)

df_cafes = pl.DataFrame(extracted_data)

if len(df_cafes) > 0:
    print(f"\nExtraction complete! Found {len(df_cafes)} locations.")
    print(df_cafes.head())
    df_cafes.write_csv("mountain_cafes_raw.csv")
    print("\nSaved to mountain_cafes_raw.csv")
else:
    print("\nExtraction failed. No data was returned.")