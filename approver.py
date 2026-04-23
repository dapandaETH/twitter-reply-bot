import json
import time
import argparse
from pathlib import Path
from browser_bot import BrowserBot
from queue_manager import load_queue, remove_from_queue

CONFIG_PATH = Path("config/keywords.json")
COOKIES_FILE = Path("cookies.json")

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def post_with_browser(tweet_url: str, reply_text: str, headless: bool = True):
    bot = BrowserBot(headless=headless)
    if not bot.login_with_cookies():
        if not COOKIES_FILE.exists():
            raise Exception("No cookies.json found. Run setup_cookies.py first.")
        raise Exception("Cookie login failed.")
    bot.reply(tweet_url, reply_text)
    bot.close()

def post_next_reply(headless: bool = True):
    config = load_config()
    queue = load_queue()

    if not queue:
        print("Queue is empty.")
        return

    approved = [q for q in queue if q.get("status") == "approved"]
    if not approved:
        print("No approved items. Change status to 'approved' in queue.json first.")
        return

    item = approved[0]

    print(f"[BROWSER] Posting reply to: {item['tweet_url']}")
    print(f"[BROWSER] Reply: {item['generated_reply']}")

    try:
        post_with_browser(item["tweet_url"], item["generated_reply"], headless=headless)
        print(f"[BROWSER] Posted successfully")
        remove_from_queue(item["id"])
    except Exception as e:
        print(f"[ERROR] Failed to post: {e}")

    time.sleep(config.get("rate_limit_delay_seconds", 36))

def post_all(headless: bool = True):
    config = load_config()
    queue = load_queue()

    approved = [q for q in queue if q.get("status") == "approved"]
    for item in approved:
        print(f"[BROWSER] Posting: {item['tweet_url']}")
        print(f"[BROWSER] Reply: {item['generated_reply']}")
        try:
            post_with_browser(item["tweet_url"], item["generated_reply"], headless=headless)
            remove_from_queue(item["id"])
        except Exception as e:
            print(f"[ERROR] Failed to post {item['id']}: {e}")
        time.sleep(config.get("rate_limit_delay_seconds", 36))

    print(f"[BROWSER] Posted {len(approved)} replies.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Post all approved replies")
    parser.add_argument("--visible", action="store_true", help="Show browser window while posting")
    args = parser.parse_args()

    headless = not args.visible

    if args.all:
        post_all(headless=headless)
    else:
        post_next_reply(headless=headless)