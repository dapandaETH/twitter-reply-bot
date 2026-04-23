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

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
    "by", "from", "as", "is", "was", "are", "were", "be", "been", "being", "have",
    "has", "had", "do", "does", "did", "will", "would", "could", "should", "may",
    "might", "must", "can", "this", "that", "these", "those", "it", "its", "he",
    "she", "they", "we", "you", "i", "my", "your", "his", "her", "their", "our",
    "what", "which", "who", "whom", "when", "where", "why", "how", "all", "each",
    "every", "both", "few", "more", "most", "other", "some", "such", "no", "nor",
    "not", "only", "same", "so", "than", "too", "very", "just", "also", "now",
    "here", "there", "then", "once", "if", "any", "about", "into", "through",
    "during", "before", "after", "above", "below", "between", "under", "again",
    "further", "then", "once", "up", "down", "out", "off", "over", "under", "again",
    "because", "while", "although", "though", "however", "therefore", "thus",
    "hence", "otherwise", "and", "or", "if", "else", "when", "where", "while",
    "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
    "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
    "自己", "这", "那", "他", "她", "它", "们", "之", "与", "但", "却", "而", "或",
    "以及", "等", "被", "由", "对", "以", "及", "如", "因", "为", "此", "其", "所",
    "已", "将", "正", "曾", "更", "再", "只", "并", "且", "或", "若", "若干", "当",
    "时", "后", "前", "中", "间", "内", "外", "每", "于", "向", "往", "从", "自",
    "已", "这个", "那个", "什么", "怎么", "如何", "为什么", "哪一个", "哪些",
    "see", "show", "here", "via", "amp", "rt", "http", "https", "www", "com",
    "twitter", "tweet", "retweet", "follow", "followers", "following", "like",
    "apr", "use", "using", "original", "translated", "replying"
}

def get_ngrams(text, n):
    words = [''.join(c for c in w if c.isalnum()).lower() for w in text.split()]
    words = [w for w in words if w and len(w) > 2 and w not in STOPWORDS]
    return [' '.join(words[i:i+n]) for i in range(len(words) - n + 1)]

def get_chinese_ngrams(text, n):
    chinese_chars = ''.join(c.lower() for c in text if '\u4e00' <= c <= '\u9fff')
    return [chinese_chars[i:i+n] for i in range(len(chinese_chars) - n + 1)]

def get_word_frequencies():
    queue = load_queue()
    phrase_counts = {}
    for item in queue:
        text = item.get("tweet_text", "").lower()
        words = [''.join(c for c in w if c.isalnum()).lower() for w in text.split()]
        words = [w for w in words if w and len(w) > 2 and w not in STOPWORDS]
        for w in words:
            phrase_counts[w] = phrase_counts.get(w, 0) + 1
        for n in [2, 3]:
            for phrase in get_ngrams(text, n):
                phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1
        for n in [2, 3]:
            for phrase in get_chinese_ngrams(text, n):
                if phrase not in STOPWORDS:
                    phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1
    sorted_phrases = sorted(phrase_counts.items(), key=lambda x: x[1], reverse=True)
    return [{"word": p, "count": c} for p, c in sorted_phrases[:50]]

@app.route("/analytics")
def analytics():
    return render_template("analytics.html")

@app.route("/api/word_frequencies")
def api_word_frequencies():
    return jsonify(get_word_frequencies())

if __name__ == "__main__":
    app.run(debug=True, port=5000)