import json
from pathlib import Path

QUEUE_PATH = Path("queue.json")

def load_queue():
    if not QUEUE_PATH.exists():
        return []
    with open(QUEUE_PATH) as f:
        return json.load(f)

def add_to_queue(item: dict):
    queue = load_queue()
    if not any(q.get("id") == item.get("id") for q in queue):
        queue.append(item)
        with open(QUEUE_PATH, "w") as f:
            json.dump(queue, f, indent=2)

def remove_from_queue(tweet_id: str):
    queue = load_queue()
    queue = [q for q in queue if q.get("id") != tweet_id]
    with open(QUEUE_PATH, "w") as f:
        json.dump(queue, f, indent=2)

def update_status(tweet_id: str, new_status: str):
    queue = load_queue()
    for item in queue:
        if item.get("id") == tweet_id:
            item["status"] = new_status
            break
    with open(QUEUE_PATH, "w") as f:
        json.dump(queue, f, indent=2)

def clear_queue():
    with open(QUEUE_PATH, "w") as f:
        json.dump([], f)