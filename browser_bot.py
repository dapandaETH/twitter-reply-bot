from pathlib import Path
from playwright.sync_api import sync_playwright

class BrowserBot:
    def __init__(self, headless: bool = True):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    def login(self, username: str, password: str):
        self.page.goto("https://x.com/login")
        self.page.fill('input[name="text"]', username)
        self.page.click('button:has-text("Next")')
        self.page.fill('input[name="password"]', password)
        self.page.click('button:has-text("Log in")')
        self.page.wait_for_url("**/home")

    def search(self, query: str, limit: int = 10):
        self.page.goto(f"https://x.com/search?q={query}&src=typed_query")
        tweets = []
        for _ in range(min(limit, 10)):
            self.page.wait_for_selector('article[data-testid="tweet"]')
            articles = self.page.query_selector_all('article[data-testid="tweet"]')
            for article in articles:
                text = article.inner_text()
                tweet_id = article.get_attribute("data-testid")
                tweets.append({"id": tweet_id, "text": text})
            self.page.click('button[aria-label="Load more"]')
        return tweets[:limit]

    def reply(self, tweet_url: str, reply_text: str):
        self.page.goto(tweet_url)
        self.page.click('button:has-text("Reply")')
        self.page.fill('div[contenteditable="true"]', reply_text)
        self.page.click('button[data-testid="tweetButton"]')

    def close(self):
        self.browser.close()
        self.playwright.stop()
