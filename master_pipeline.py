from playwright.sync_api import sync_playwright
from google import genai
from google.genai import types
from pydantic import BaseModel
import urllib.parse
import time

# --- 1. NEW LLM CONFIGURATION ---
client = genai.Client(api_key="AIzaSyAzCO-dpZDylCa0I5X7pcQ8Y3bACf2gmog")

class CafeInsights(BaseModel):
    noise_level: str
    ergonomics: str
    laptop_friendly: str

# --- 2. THE BULLETPROOF SCRAPER ---
def scrape_local_reviews(cafe_name, location="Himachal Pradesh", scroll_attempts=8):
    search_query = f"{cafe_name} {location}"
    print(f"\n[1/3] Scraping data for: {search_query}...")
    
    extracted_reviews = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) 
        context = browser.new_context(locale="en-US")
        page = context.new_page()
        
        try:
            encoded_query = urllib.parse.quote(search_query)
            direct_url = f"https://www.google.com/maps/search/{encoded_query}?hl=en"
            
            print("Loading direct Maps URL...")
            page.goto(direct_url, timeout=60000)
            
            # Let Google load the initial view
            time.sleep(5) 
            
            # THE NEW FIX: The "List View" Bypass
            # Check if Google gave us a list of results instead of a direct profile
            first_result_link = page.locator("a[href*='/maps/place/']").first
            if first_result_link.is_visible():
                print("Caught the 'List View' trap! Clicking the first result...")
                first_result_link.click()
                time.sleep(4) # Wait for the cafe profile panel to slide in
            
            print("Waiting for Reviews tab...")
            reviews_tab = page.locator("button[aria-label*='Reviews'], button:has-text('Reviews'), div:has-text('Reviews')[role='tab']").first
            reviews_tab.wait_for(timeout=15000)
            reviews_tab.click()
            time.sleep(3) 
            
            print(f"Scrolling down {scroll_attempts} times...")
            for _ in range(scroll_attempts):
                current_reviews = page.locator(".wiI7pd")
                if current_reviews.count() > 0:
                    current_reviews.last.scroll_into_view_if_needed()
                    page.mouse.wheel(0, 500)
                time.sleep(2) 
                
            more_buttons = page.locator("button:has-text('More')")
            for i in range(more_buttons.count()):
                try:
                    if more_buttons.nth(i).is_visible():
                        more_buttons.nth(i).click(timeout=1000)
                except:
                    pass 
            time.sleep(1) 
            
            review_elements = page.locator(".wiI7pd, .MyEned").all_inner_texts()
            extracted_reviews = list(set([text.strip() for text in review_elements if text.strip()]))
            
        except Exception as e:
            print(f"\n❌ Scraper obstacle: {e}")
            page.screenshot(path="debug_error.png")
            print("Check 'debug_error.png' in your project folder.")
            
        finally:
            browser.close()
            
    return extracted_reviews

# --- 3. AI EXTRACTION FUNCTION ---
# --- 3. AI EXTRACTION FUNCTION (Now with Auto-Retry) ---
def extract_insights_with_ai(reviews_list, max_retries=3):
    print(f"\n[2/3] Passing {len(reviews_list)} unique reviews to Gemini 2.5 Flash...")
    
    combined_text = "\n\n".join(reviews_list)
    
    prompt = f"""
    You are a strict data extraction pipeline analyzing cafe reviews for digital nomads. 
    Extract the infrastructure details based on the provided text.

    Rules for extraction:
    - "noise_level": strictly 'Quiet', 'Moderate', 'Loud', or 'Unknown'
    - "ergonomics": strictly 'Good', 'Poor', or 'Unknown'
    - "laptop_friendly": strictly 'Yes', 'Tolerated', 'No', or 'Unknown'

    Reviews:
    {combined_text}
    """

    # THE FIX: Exponential Backoff Loop
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=CafeInsights,
                    temperature=0.1, 
                ),
            )
            return response.text
            
        except Exception as e:
            print(f"⚠️ API Error on attempt {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                wait_time = 15 * (attempt + 1) # Waits 15s, then 30s...
                print(f"Sleeping for {wait_time} seconds before retrying...")
                time.sleep(wait_time)
            else:
                print("❌ Max retries hit. Google's servers are too busy. Skipping for now.")
                return None

# --- 4. EXECUTION ---
import json

if __name__ == "__main__":
    print("🚀 Starting V2 Database Upgrade...")
    
    # THE FIX: Added 'r' before the string to fix the Windows \s warning
    try:
        with open(r'premium-nomad-map\src\cafes.json', 'r', encoding='utf-8') as f:
            cafes = json.load(f)
    except FileNotFoundError:
        print("Error: Could not find cafes.json. Check the file path.")
        exit()

    for cafe in cafes:
        if 'noise_level' in cafe:
            print(f"⏩ Skipping {cafe['name']} - already processed.")
            continue
            
        reviews = scrape_local_reviews(cafe['name'])
        
        if reviews:
            ai_json_string = extract_insights_with_ai(reviews)
            
            # Only update if the AI successfully returned data
            if ai_json_string:
                try:
                    ai_data = json.loads(ai_json_string)
                    cafe['noise_level'] = ai_data.get('noise_level', 'Unknown')
                    cafe['ergonomics'] = ai_data.get('ergonomics', 'Unknown')
                    cafe['laptop_friendly'] = ai_data.get('laptop_friendly', 'Unknown')
                except json.JSONDecodeError:
                    print(f"Failed to parse JSON for {cafe['name']}")
        else:
            print(f"Could not scrape data for {cafe['name']}")
            
        # THE FIX: Use raw string here too
        with open(r'premium-nomad-map\src\cafes_v2.json', 'w', encoding='utf-8') as f:
            json.dump(cafes, f, indent=2)
            
        time.sleep(5) 

    print("\n🎉 V2 Database Upgrade Complete!")