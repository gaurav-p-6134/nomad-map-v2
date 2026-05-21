import json
import time
from playwright.sync_api import sync_playwright, TimeoutError

def run_scraper():
    # 1. Load your original list of cafes
    # Replace this with the actual path to your starting JSON
    input_file = r'premium-nomad-map\src\cafes_v2.json' 
    output_file = r'premium-nomad-map\src\cafes_raw.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        cafes = json.load(f)

    print(f"🚀 Starting Phase 1 Extraction for {len(cafes)} cafes...")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) 
        context = browser.new_context()
        page = context.new_page()

        processed_cafes = []

        for i, cafe in enumerate(cafes):
            name = cafe['name']
            location = cafe.get('location', 'Himachal Pradesh')
            search_query = f"{name} {location}"
            
            print(f"\n[{i+1}/{len(cafes)}] Investigating: {name}...")

            # Go to Google Maps search directly
            page.goto(f"https://www.google.com/maps/search/{search_query.replace(' ', '+')}")
            time.sleep(3)

            # --- FILTER 1: Is it closed? ---
            page_text = page.content().lower()
            if "temporarily closed" in page_text or "permanently closed" in page_text:
                print(f"🚫 Skipping {name} - Marked as closed.")
                continue # Skip to the next cafe

            # Handle the "List View" trap if Maps shows multiple results
            if page.locator("a[href*='/maps/place/']").first.is_visible():
                print("   Clicking first search result...")
                page.locator("a[href*='/maps/place/']").first.click()
                time.sleep(3)

            # --- FILTER 2: Does it actually have reviews? ---
            try:
                print("   Looking for Reviews tab...")
                reviews_tab = page.locator("button[aria-label*='Reviews'], button:has-text('Reviews'), div:has-text('Reviews')[role='tab']").first
                reviews_tab.wait_for(timeout=5000) # Only wait 5 seconds, not 15
                reviews_tab.click()
                time.sleep(2)
            except TimeoutError:
                print(f"⚠️ No Reviews tab found for {name}. Skipping to keep data quality high.")
                continue # Skip to the next cafe

            # Scroll to load reviews
            print("   Scrolling to collect data...")
            for _ in range(5): # Scroll 5 times
                page.mouse.wheel(0, 3000)
                time.sleep(1.5)

            # Extract the review text
            review_elements = page.locator(".wiI7pd").all()
            raw_texts = [el.inner_text() for el in review_elements]

            # --- FILTER 3: Refine the inputs (Drop useless short reviews) ---
            meaningful_reviews = [text for text in raw_texts if len(text) > 50]
            
            # Deduplicate
            unique_reviews = list(set(meaningful_reviews))

            if len(unique_reviews) < 3:
                print(f"⚠️ {name} only has {len(unique_reviews)} meaningful reviews. Dropping for quality control.")
                continue

            print(f"✅ Successfully extracted {len(unique_reviews)} high-quality reviews for {name}.")

            # Save the raw data into our new pipeline object
            cafe['raw_reviews'] = unique_reviews
            processed_cafes.append(cafe)

            # Save progress incrementally so we don't lose data if it crashes
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(processed_cafes, f, indent=2)

        browser.close()
        print(f"\n🎉 Extraction Complete! {len(processed_cafes)} premium cafes saved to {output_file}.")

if __name__ == "__main__":
    run_scraper()