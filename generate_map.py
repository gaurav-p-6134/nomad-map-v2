import polars as pl
import folium
import random

print("Loading raw cafe data...")
# 1. Load the freshly scraped data
df = pl.read_csv("mountain_cafes_raw.csv")

# 2. Enrich the data with simulated "Tech Nomad" scores for the MVP
# In a real product, this would come from scraping Google Reviews or manual verification.
random.seed(42) # Keeps the random data consistent across reloads
tech_scores = [round(random.uniform(4.0, 9.8), 1) for _ in range(len(df))]
power_backups = [random.choice(["None", "Inverter", "Full Generator"]) for _ in range(len(df))]
sun_entries = [f"0{random.randint(7,9)}:{random.choice(['00', '15', '30', '45'])} AM" for _ in range(len(df))]

# Add the new columns to our Polars DataFrame
df = df.with_columns([
    pl.Series("tech_score", tech_scores),
    pl.Series("power_backup", power_backups),
    pl.Series("sun_entry", sun_entries)
])

print("Initializing map...")
# 3. Initialize the Map
m = folium.Map(location=[31.5, 77.0], zoom_start=7, tiles="CartoDB dark_matter")

# 4. Add markers for all 223 cafes with color-coding logic
for row in df.iter_rows(named=True):
    # Color-code based on tech score to make the map instantly scannable
    if row['tech_score'] >= 8.0:
        color = "green"
        icon = "star"
    elif row['tech_score'] >= 6.0:
        color = "orange"
        icon = "info-sign"
    else:
        color = "red"
        icon = "remove-circle"

    popup_html = f"""
    <div style="font-family: Arial, sans-serif; min-width: 220px; color: #333;">
        <h4 style="margin-bottom: 2px; color: #000;">{row['name']}</h4>
        <span style="font-size: 11px; color: gray; text-transform: uppercase;">{row['hub']}</span>
        <hr style="margin: 8px 0;">
        <p style="margin: 4px 0;"><b>Tech Score:</b> {row['tech_score']}/10</p>
        <p style="margin: 4px 0;"><b>Power Backup:</b> {row['power_backup']}</p>
        <p style="margin: 4px 0;"><b>Valley Sun Entry:</b> {row['sun_entry']}</p>
    </div>
    """
    
    folium.Marker(
        location=[row['latitude'], row['longitude']],
        popup=folium.Popup(popup_html, max_width=300),
        icon=folium.Icon(color=color, icon=icon),
        tooltip=row['name']
    ).add_to(m)

# 5. Save the final product
output_file = "nomad_mountain_map_pro.html"
m.save(output_file)
print(f"Success! Populated map with {len(df)} locations: {output_file}")