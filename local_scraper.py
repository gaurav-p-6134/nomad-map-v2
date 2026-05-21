from playwright.sync_api import sync_playwright
import time

def scrape_local_reviews(cafe_name, location="Himachal Pradesh", scroll_attempts=8):
    search_query = f"{cafe_name} {location}"
    print(f"Starting local crawler for: {search_query}...")
    
    extracted_reviews = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False) 
        page = browser.new_page()
        
        try:
            print("Loading Google Maps...")
            page.goto("https://www.google.com/maps", timeout=60000)
            
            print("Waiting for search box...")
            search_box = page.locator("input#searchboxinput, input[name='q']").first
            search_box.wait_for(timeout=15000)
            search_box.fill(search_query)
            page.keyboard.press("Enter")
            
            print("Waiting for place details and Reviews tab...")
            reviews_tab = page.locator("button[aria-label*='Reviews'], button:has-text('Reviews')").first
            reviews_tab.wait_for(timeout=15000)
            reviews_tab.click()
            
            print("Letting the review panel render...")
            time.sleep(3) 
            
            # FIX 1: Targeted Scrolling to trigger infinite load
            print(f"Scrolling down {scroll_attempts} times to load high-volume data...")
            for _ in range(scroll_attempts):
                current_reviews = page.locator(".wiI7pd")
                if current_reviews.count() > 0:
                    # Force the browser to look at the very bottom review
                    current_reviews.last.scroll_into_view_if_needed()
                    # Give it a slight nudge down to trigger the network fetch
                    page.mouse.wheel(0, 500)
                time.sleep(2) # Wait for new reviews to pop into the DOM
                
            # FIX 2: Find and click all "More" buttons to expand long reviews
            print("Expanding truncated reviews...")
            more_buttons = page.locator("button:has-text('More')")
            for i in range(more_buttons.count()):
                try:
                    if more_buttons.nth(i).is_visible():
                        more_buttons.nth(i).click(timeout=1000)
                except:
                    pass # Ignore if it can't be clicked
            
            time.sleep(1) # Let the text expand
            
            # Extract final text
            print("Extracting text from DOM...")
            review_elements = page.locator(".wiI7pd, .MyEned").all_inner_texts()
            
            extracted_reviews = [text.strip() for text in review_elements if text.strip()]
            
        except Exception as e:
            print(f"\n❌ Crawler hit an obstacle: {e}")
            
        finally:
            browser.close()
            
    return extracted_reviews

if __name__ == "__main__":
    target = "Tashi Delek Cafe Dharamkot"
    # Upping scroll attempts to 8 to pull a solid chunk of data
    reviews = scrape_local_reviews(target, scroll_attempts=8)
    
    print(f"\n✅ Successfully ripped {len(reviews)} reviews directly from the DOM!")
    print("-" * 50)
    for i, r in enumerate(reviews[:5]): # Let's preview the first 5
        print(f"{i+1}. {r[:150]}...\n")