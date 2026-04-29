import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from browser_bot import BrowserBot
from twitter_api import post_reply
from opencode_client import generate_reply
from reply_prompter import build_prompt
from queue_manager import add_to_queue, load_queue

load_dotenv()

CONFIG_PATH = Path("config/keywords.json")
HISTORY_PATH = Path("history.json")
COOKIES_FILE = Path("cookies.json")

_config_cache = None
_config_mtime = None
_reply_times = []
RATE_WINDOW_SECONDS = 15 * 60
MAX_REPLIES_PER_WINDOW = 10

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
                now = time.time()
                _reply_times[:] = [t for t in _reply_times if now - t < RATE_WINDOW_SECONDS]
                if len(_reply_times) >= MAX_REPLIES_PER_WINDOW:
                    print(f"[RATE] Max {len(_reply_times)}/{MAX_REPLIES_PER_WINDOW} replies reached in window, skipping...")
                    break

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
                    "tweet_text": tweet.get("text", ""),
                    "tweet_url": f"https://x.com/i/web/status/{tweet_id}",
                    "generated_reply": reply,
                    "status": "pending",
                    "created_at": tweet.get("created_at", None),
                    "keyword": keyword
                }
                add_to_queue(queue_item)
                current_queue.append(queue_item)
                _reply_times.append(time.time())
                print(f"[QUEUE] Added reply for tweet {tweet_id}")

        try:
            bot.close()
        except Exception as e:
            print(f"[WARN] Error closing browser: {e}")

        delay = search_interval
        print(f"[INFO] Search complete. Sleeping {delay}s before next cycle...")
        time.sleep(delay)

        bot = BrowserBot(headless=True)
        if not bot.login_with_cookies():
            print("[ERROR] Re-login failed, stopping.")
            try:
                bot.close()
            except Exception:
                pass
            break

if __name__ == "__main__":
    search_and_queue()
