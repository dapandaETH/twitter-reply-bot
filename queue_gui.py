#!/usr/bin/env python3
import json
import sys
from pathlib import Path
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

sys.path.insert(0, str(Path(__file__).parent))
from queue_manager import load_queue, update_status, remove_from_queue

QUEUE_PATH = Path("queue.json")

@app.route("/")
def index():
    queue = load_queue()
    pending = approved = posted = failed = 0
    for item in queue:
        status = item.get("status", "pending")
        if status == "pending":
            pending += 1
        elif status == "approved":
            approved += 1
        elif status == "posted":
            posted += 1
        elif status == "failed":
            failed += 1

    return render_template("queue.html", queue=queue,
                           pending=pending, approved=approved,
                           posted=posted, failed=failed)

@app.route("/api/update_status", methods=["POST"])
def api_update_status():
    data = request.json
    tweet_id = data.get("tweet_id")
    new_status = data.get("status")
    if tweet_id and new_status:
        update_status(tweet_id, new_status)
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Missing parameters"})

@app.route("/api/delete", methods=["POST"])
def api_delete():
    data = request.json
    tweet_id = data.get("tweet_id")
    if tweet_id:
        remove_from_queue(tweet_id)
        return jsonify({"success": True})
    return jsonify({"success": False, "error": "Missing tweet_id"})

if __name__ == "__main__":
    app.run(debug=True, port=5000)