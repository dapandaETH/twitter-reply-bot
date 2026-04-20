import json
import os
from pathlib import Path
from dotenv import load_dotenv
from browser_bot import BrowserBot
from haiku_client import generate_reply
from reply_prompter import build_prompt
from queue_manager import add_to_queue, load_queue

load_dotenv()

CONFIG_PATH = Path("config/keywords.json")
HISTORY_PATH = Path("history.json")

def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)

def load_history():
    if HISTORY_PATH.exists():
        with open(HISTORY_PATH) as f:
            return json.load(f)
    return []

def save_history(history: list):
    with open(HISTORY_PATH, "w") as f:
        json.dump(history, f)

def search_and_queue():
    config = load_config()
    history = load_history()
    queue = load_queue()

    bot = BrowserBot(headless=True)

    twitter_username = os.getenv("TWITTER_USERNAME")
    twitter_password = os.getenv("TWITTER_PASSWORD")
    if twitter_username and twitter_password:
        bot.login(twitter_username, twitter_password)

    for keyword in config["keywords"]:
        tweets = bot.search(keyword, limit=config.get("search_results_per_keyword", 10))

        for tweet in tweets:
            tweet_id = tweet.get("id", "").replace("tweet_", "")

            if tweet_id in history:
                continue
            if any(q.get("id") == tweet_id for q in queue):
                continue

            prompt = build_prompt(tweet["text"])
            reply = generate_reply(prompt, config["haiku_api"])

            queue_item = {
                "id": tweet_id,
                "tweet_text": tweet["text"],
                "tweet_url": f"https://x.com/i/web/status/{tweet_id}",
                "generated_reply": reply,
                "status": "pending"
            }
            add_to_queue(queue_item)

    bot.close()
    print(f"Done. {len(load_queue())} items in queue.")

if __name__ == "__main__":
    search_and_queue()