import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from browser_bot import BrowserBot
from twitter_api import post_reply
from haiku_client import generate_reply
from reply_prompter import build_prompt
from queue_manager import add_to_queue, load_queue

load_dotenv()

CONFIG_PATH = Path("config/keywords.json")
HISTORY_PATH = Path("history.json")
COOKIES_FILE = Path("cookies.json")

_config_cache = None
_config_mtime = None

def load_config(reload=False):
    global _config_cache, _config_mtime
    if _config_cache is None or reload:
        mtime = CONFIG_PATH.stat().st_mtime
        if _config_mtime != mtime:
            _config_mtime = mtime
            with open(CONFIG_PATH) as f:
                _config_cache = json.load(f)
            print(f"[CONFIG] Reloaded keywords: {_config_cache['keywords']}")
    return _config_cache

def load_history():
    if HISTORY_PATH.exists():
        with open(HISTORY_PATH) as f:
            return json.load(f)
    return []

def save_history(history: list):
    with open(HISTORY_PATH, "w") as f:
        json.dump(history, f)

def search_and_queue():
    config = load_config(reload=True)
    history = load_history()
    queue = load_queue()
    search_interval = config.get("search_interval_seconds", 1800)

    bot = BrowserBot(headless=True)

    if not bot.login_with_cookies():
        if not COOKIES_FILE.exists():
            print("[ERROR] No cookies.json found. Run setup_cookies.py first.")
            bot.close()
            return
        print("[ERROR] Cookie login failed.")
        bot.close()
        return

    print("[BROWSER] Logged in via cookies")

    while True:
        config = load_config(reload=True)
        current_queue = load_queue()

        for keyword in config["keywords"]:
            try:
                tweets = bot.search(keyword, limit=config.get("search_results_per_keyword", 10))
                print(f"[BROWSER] Found {len(tweets)} tweets for '{keyword}'")
            except Exception as e:
                print(f"[ERROR] Search failed for '{keyword}': {e}")
                continue

            for tweet in tweets:
                tweet_id = tweet.get("id", "").replace("tweet_", "")

                if tweet_id in history:
                    continue
                if any(q.get("id") == tweet_id for q in current_queue):
                    continue

                try:
                    prompt = build_prompt(tweet["text"])
                    reply = generate_reply(prompt, config["haiku_api"])
                except Exception as e:
                    print(f"[ERROR] Failed to generate reply for {tweet_id}: {e}")
                    continue

                queue_item = {
                    "id": tweet_id,
                    "tweet_text": tweet["text"],
                    "tweet_url": f"https://x.com/i/web/status/{tweet_id}",
                    "generated_reply": reply,
                    "status": "pending"
                }
                add_to_queue(queue_item)
                current_queue.append(queue_item)
                print(f"[QUEUE] Added reply for tweet {tweet_id}")

        bot.close()

        delay = search_interval
        print(f"[INFO] Search complete. Sleeping {delay}s before next cycle...")
        time.sleep(delay)

        bot = BrowserBot(headless=True)
        if not bot.login_with_cookies():
            print("[ERROR] Re-login failed, stopping.")
            bot.close()
            break

if __name__ == "__main__":
    search_and_queue()
