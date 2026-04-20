import json
import os
import time
import argparse
from pathlib import Path
from dotenv import load_dotenv
from browser_bot import BrowserBot
from queue_manager import load_queue, remove_from_queue

load_dotenv()

CONFIG_PATH = Path("config/keywords.json")

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def post_next_reply():
    config = load_config()
    queue = load_queue()

    if not queue:
        print("Queue is empty.")
        return

    pending = [q for q in queue if q.get("status") == "pending"]
    if not pending:
        print("No pending items.")
        return

    item = pending[0]

    bot = BrowserBot(headless=False)
    twitter_username = os.getenv("TWITTER_USERNAME")
    twitter_password = os.getenv("TWITTER_PASSWORD")
    if twitter_username and twitter_password:
        bot.login(twitter_username, twitter_password)

    print(f"Posting reply to: {item['tweet_url']}")
    print(f"Reply: {item['generated_reply']}")

    bot.reply(item["tweet_url"], item["generated_reply"])
    time.sleep(config.get("rate_limit_delay_seconds", 36))

    remove_from_queue(item["id"])
    bot.close()
    print("Posted successfully.")

def post_all():
    config = load_config()
    queue = load_queue()

    bot = BrowserBot(headless=False)
    twitter_username = os.getenv("TWITTER_USERNAME")
    twitter_password = os.getenv("TWITTER_PASSWORD")
    if twitter_username and twitter_password:
        bot.login(twitter_username, twitter_password)

    pending = [q for q in queue if q.get("status") == "pending"]
    for item in pending:
        print(f"Posting: {item['tweet_url']}")
        print(f"Reply: {item['generated_reply']}")
        bot.reply(item["tweet_url"], item["generated_reply"])
        remove_from_queue(item["id"])
        time.sleep(config.get("rate_limit_delay_seconds", 36))

    bot.close()
    print(f"Posted {len(pending)} replies.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Post all pending replies")
    args = parser.parse_args()

    if args.all:
        post_all()
    else:
        post_next_reply()
