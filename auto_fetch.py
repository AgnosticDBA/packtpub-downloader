from playwright.sync_api import sync_playwright
import json
import os
import time

def auto_fetch():
    print("🚀 Starting Packt Library Auto-Scanner (STEALTH MODE v3)...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )
        
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        
        page = context.new_page()
        page.set_default_navigation_timeout(60000) # Give it 60 seconds
        
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        session_data = {"auth": None, "cookie": None}
        all_books = []
        captured_ids = set()

        def handle_request(request):
            if "subscription.packtpub.com" in request.url:
                auth = request.headers.get("authorization")
                if auth and auth.startswith("Bearer "):
                    session_data["auth"] = auth

        def handle_response(response):
            if "entitlements" in response.url or "products" in response.url:
                try:
                    cookies = context.cookies()
                    cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies])
                    session_data["cookie"] = cookie_str
                    data = response.json()
                    books = data.get('data', []) or data.get('products', [])
                    if books:
                        added = 0
                        for b in books:
                            p_id = b.get('productId')
                            if p_id and p_id not in captured_ids:
                                all_books.append(b)
                                captured_ids.add(p_id)
                                added += 1
                        if added > 0:
                            print(f"✅ Found {added} new books. Total indexed: {len(all_books)}")
                            with open('books_cache.json', 'w') as f:
                                json.dump({"message": "success", "data": all_books}, f, indent=4)
                except: pass

        page.on("request", handle_request)
        page.on("response", handle_response)

        print("📍 Navigating to login... Please sign in manually when the page loads.")
        
        # Changed wait_until to 'load' instead of 'networkidle' to avoid timeouts
        try:
            page.goto("https://subscription.packtpub.com/login", wait_until="load")
        except Exception as e:
            print(f"⚠️ Page load took a while, but continuing: {e}")
        
        print("⏳ Waiting for you to log in...")
        
        # Wait for the user to reach the library page
        while "/library" not in page.url and "/owned-products" not in page.url:
            time.sleep(1)
        
        print("🔓 Login detected! Extracting session keys...")
        time.sleep(5) 

        if session_data["auth"] and session_data["cookie"]:
            user_py_content = f"""# -*- coding: utf-8 -*-
class User:
    RAW_COOKIE = \"\"\"{session_data['cookie']}\"\"\"
    AUTH_HEADER = \"\"\"{session_data['auth']}\"\"\"

    def __init__(self, username, password):
        self.header = {{
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Authorization": self.AUTH_HEADER,
            "Cookie": self.RAW_COOKIE,
            "Origin": "https://subscription.packtpub.com",
            "Referer": "https://subscription.packtpub.com/library"
        }}

    def get_header(self):
        return self.header
"""
            with open('user.py', 'w') as f:
                f.write(user_py_content)
            print("💾 Updated user.py with fresh tokens.")

        print("📖 Scanning library pages (Auto-Pagination)...")
        page_num = 1
        while True:
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(3)
            
            # Look for ANY next button variant
            next_button = page.locator("a.pagination-next, button:has-text('Next'), .next-page-link, [aria-label='Next']").first
            if next_button.is_visible() and next_button.is_enabled():
                print(f"📄 Switched to page {page_num + 1}...")
                next_button.click()
                page_num += 1
                time.sleep(4)
            else:
                print("🏁 End of library reached.")
                break

        print(f"🎉 Success! {len(all_books)} books total indexed in books_cache.json.")
        browser.close()

if __name__ == "__main__":
    auto_fetch()
