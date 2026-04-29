import json
import asyncio
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

COOKIES_FILE = Path("cookies.json")

class BrowserBot:
    def __init__(self, headless: bool = True):
        if asyncio.get_event_loop().is_running():
            asyncio.set_event_loop(asyncio.new_event_loop())
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu"
            ]
        )
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    def login(self, username: str, password: str):
        self.page.goto("https://x.com/i/flow/login", timeout=60000)
        self.page.wait_for_timeout(5000)
        self.page.fill('input[name="text"]', username)
        self.page.click('button:has-text("Next")')
        self.page.wait_for_timeout(3000)
        self.page.fill('input[name="password"]', password)
        self.page.click('button:has-text("Log in")')
        self.page.wait_for_url("**/home", timeout=60000)
        self.save_cookies()

    def save_cookies(self):
        cookies = self.context.cookies()
        with open(COOKIES_FILE, "w") as f:
            json.dump(cookies, f)
        print(f"[COOKIES] Saved {len(cookies)} cookies")

    def load_cookies(self):
        if COOKIES_FILE.exists():
            with open(COOKIES_FILE) as f:
                cookies = json.load(f)
            valid_same_site = {"Strict", "Lax", None}
            for cookie in cookies:
                same_site = cookie.get("sameSite")
                if same_site not in valid_same_site:
                    cookie["sameSite"] = "Lax"
            self.context.add_cookies(cookies)
            print(f"[COOKIES] Loaded {len(cookies)} cookies")
            return True
        return False

    def login_with_cookies(self):
        if self.load_cookies():
            self.page.goto("https://x.com/home", timeout=60000)
            self.page.wait_for_timeout(3000)
            if "login" not in self.page.url:
                print("[COOKIES] Logged in via cookies")
                return True
        print("[COOKIES] Cookie login failed, need fresh login")
        return False

    def search(self, query: str, limit: int = 10):
        self.page.goto(f"https://x.com/search?q={query}&src=typed_query", timeout=60000)
        self.page.wait_for_timeout(15000)
        tweets = []
        seen_ids = set()
        for _ in range(min(limit, 10)):
            try:
                self.page.wait_for_selector('article[role="article"]', timeout=8000)
            except:
                break
            articles = self.page.query_selector_all('article[role="article"]')
            for article in articles:
                text = article.inner_text()
                time_elem = article.query_selector('time')
                tweet_time = None
                if time_elem:
                    tweet_time = time_elem.get_attribute("datetime")
                links = article.query_selector_all('a[href*="/status/"]')
                for link in links:
                    href = link.get_attribute("href")
                    if href and "/status/" in href:
                        parts = href.split("/status/")
                        if len(parts) > 1:
                            tweet_id = parts[1].split("?")[0].split("/")[0]
                            if tweet_id and tweet_id not in seen_ids:
                                seen_ids.add(tweet_id)
                                tweets.append({"id": tweet_id, "text": text, "created_at": tweet_time})
                                break
            load_more = self.page.query_selector('button[aria-label="Load more"]')
            if load_more:
                load_more.click()
                self.page.wait_for_timeout(2000)
            else:
                break
        return tweets[:limit]

    def reply(self, tweet_url: str, reply_text: str, max_retries: int = 3):
        for attempt in range(max_retries):
            try:
                self.page.goto(tweet_url, timeout=90000)
                self.page.wait_for_timeout(5000)
                reply_btn = self.page.wait_for_selector('[data-testid="reply"]', timeout=30000)
                reply_btn.click()
                self.page.wait_for_timeout(2000)
                textarea = self.page.wait_for_selector('[data-testid="tweetTextarea_0"]', timeout=10000)
                textarea.fill(reply_text)
                self.page.wait_for_timeout(2000)
                btn = self.page.wait_for_selector('[data-testid="tweetButton"]:not([disabled])', timeout=20000)
                btn.click()
                self.page.wait_for_timeout(3000)
                return
            except Exception as e:
                print(f"[RETRY] Attempt {attempt + 1} failed: {e}")
                if attempt == max_retries - 1:
                    raise

    def close(self):
        try:
            self.browser.close()
        except Exception:
            pass
        try:
            self.playwright.stop()
        except Exception:
            pass
