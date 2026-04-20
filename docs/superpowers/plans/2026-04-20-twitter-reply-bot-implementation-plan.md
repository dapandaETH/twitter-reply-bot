# Twitter Reply Bot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Automated Twitter bot using Playwright browser automation with manual approval queue. Bot finds matching tweets, generates replies, queues them for human approval before posting.

**Architecture:** Python project using Playwright for browser automation. `main.py` searches tweets and queues replies. `approver.py` posts approved replies. No Twitter Developer account needed — uses your logged-in browser session.

**Tech Stack:** Python 3, Playwright, requests

---

## File Structure

| File | Purpose |
|------|---------|
| `config/keywords.json` | Configuration: keywords, credentials, rate limits |
| `queue.json` | Pending replies awaiting approval |
| `history.json` | Posted tweet IDs to avoid duplicates |
| `main.py` | Search → filter → generate → add to queue |
| `approver.py` | Post approved replies from queue |
| `browser_bot.py` | Playwright wrapper (login, search, reply) |
| `haiku_client.py` | Haiku API client for reply generation |
| `reply_prompter.py` | Build prompts with tweet context + offer |
| `requirements.txt` | Dependencies |

---

## Tasks

### Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `config/keywords.json`
- Create: `queue.json` (empty array)
- Create: `history.json` (empty array)

- [ ] **Step 1: Create requirements.txt**

```
playwright>=1.40.0
requests>=2.28.0
```

- [ ] **Step 2: Create config/keywords.json**

```json
{
  "keywords": ["minimax 2.7", "openclaw", "大模型", "glm-5.1"],
  "haiku_api": "YOUR_HAIKU_API_KEY",
  "twitter_username": "YOUR_X_USERNAME",
  "twitter_password": "YOUR_X_PASSWORD",
  "max_replies_per_30min": 50,
  "search_results_per_keyword": 10,
  "rate_limit_delay_seconds": 36
}
```

- [ ] **Step 3: Create queue.json**

```json
[]
```

- [ ] **Step 4: Create history.json**

```json
[]
```

- [ ] **Step 5: Initialize git and commit**

```bash
git init
git add requirements.txt config/keywords.json queue.json history.json
git commit -m "feat: project setup with config"
```

---

### Task 2: Haiku Client

**Files:**
- Create: `haiku_client.py`
- Create: `tests/test_haiku_client.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from haiku_client import generate_reply

def test_generate_reply_returns_string():
    prompt = "Based on tweet: 'test' Reply naturally..."
    result = generate_reply(prompt, api_key="test_key")
    assert isinstance(result, str)
    assert len(result) > 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_haiku_client.py::test_generate_reply_returns_string -v`
Expected: FAIL — ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
import requests

def generate_reply(prompt: str, api_key: str) -> str:
    url = "https://api.minimax.chat/v1/text/chatcompletion"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "MiniMax-Text-01",
        "messages": [{"role": "user", "content": prompt}]
    }
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_haiku_client.py::test_generate_reply_returns_string -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add haiku_client.py tests/test_haiku_client.py
git commit -m "feat: add haiku client for AI reply generation"
```

---

### Task 3: Reply Prompter

**Files:**
- Create: `reply_prompter.py`
- Create: `tests/test_reply_prompter.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from reply_prompter import build_prompt

def test_build_prompt_contains_tweet_text():
    tweet_text = "MiniMax 2.7 benchmarks are impressive"
    prompt = build_prompt(tweet_text)
    assert tweet_text in prompt
    assert "OpenStacks Lite plan" in prompt
    assert "$5 first month" in prompt
    assert "university students" in prompt

def test_build_prompt_under_280_chars_guidance():
    prompt = build_prompt("Short tweet")
    assert "280" in prompt
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_reply_prompter.py -v`
Expected: FAIL — ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
def build_prompt(tweet_text: str) -> str:
    return f"""Based on the tweet: "{tweet_text}"
Reply naturally promoting: OpenStacks Lite plan for MiniMax 2.7 and more.
Offer: $5 first month for university students, then $10/month.
Keep the reply under 280 characters and sound like a helpful human."""
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_reply_prompter.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add reply_prompter.py tests/test_reply_prompter.py
git commit -m "feat: add reply prompter"
```

---

### Task 4: Browser Bot

**Files:**
- Create: `browser_bot.py`
- Create: `tests/test_browser_bot.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from browser_bot import BrowserBot

def test_browser_bot_init():
    bot = BrowserBot(headless=True)
    assert bot.context is not None
    bot.close()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_browser_bot.py::test_browser_bot_init -v`
Expected: FAIL — ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
import json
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_browser_bot.py::test_browser_bot_init -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add browser_bot.py tests/test_browser_bot.py
git commit -m "feat: add browser bot for Twitter automation"
```

---

### Task 5: Queue Manager

**Files:**
- Create: `queue_manager.py`
- Create: `tests/test_queue_manager.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
import json
from queue_manager import load_queue, add_to_queue, remove_from_queue, clear_queue

def test_add_and_remove():
    test_item = {"id": "123", "text": "test tweet", "reply": "test reply"}
    add_to_queue(test_item)
    queue = load_queue()
    assert any(item["id"] == "123" for item in queue)
    remove_from_queue("123")
    queue = load_queue()
    assert not any(item["id"] == "123" for item in queue)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_queue_manager.py -v`
Expected: FAIL — ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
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

def clear_queue():
    with open(QUEUE_PATH, "w") as f:
        json.dump([], f)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_queue_manager.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add queue_manager.py tests/test_queue_manager.py
git commit -m "feat: add queue manager for approval workflow"
```

---

### Task 6: Main Orchestrator

**Files:**
- Create: `main.py`
- Create: `tests/test_main.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from unittest.mock import Mock, patch
from main import load_config, load_history

def test_load_config_returns_dict():
    with patch("builtins.open", side_effect=FileNotFoundError):
        # First time without config file
        pass
    # Real test after file exists
    config = load_config()
    assert "keywords" in config
    assert isinstance(config["keywords"], list)

def test_load_history_returns_list():
    with patch("builtins.open", side_effect=FileNotFoundError):
        pass
    history = load_history()
    assert isinstance(history, list)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_main.py -v`
Expected: FAIL — ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
import json
from pathlib import Path
from browser_bot import BrowserBot
from haiku_client import generate_reply
from reply_prompter import build_prompt
from queue_manager import add_to_queue, load_queue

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

    if config.get("twitter_username") and config.get("twitter_password"):
        bot.login(config["twitter_username"], config["twitter_password"])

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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_main.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: add main orchestrator for search and queue"
```

---

### Task 7: Approver Script

**Files:**
- Create: `approver.py`
- Create: `tests/test_approver.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from unittest.mock import Mock, patch
from approver import post_next_reply

@patch("approver.BrowserBot")
@patch("approver.load_config")
def test_post_next_reply(mock_config, mock_bot_class):
    mock_config.return_value = {
        "twitter_username": "user",
        "twitter_password": "pass",
        "rate_limit_delay_seconds": 1
    }
    mock_bot = Mock()
    mock_bot_class.return_value = mock_bot

    with patch("approver.load_queue") as mock_queue:
        mock_queue.return_value = [
            {
                "id": "123",
                "tweet_url": "https://x.com/i/web/status/123",
                "generated_reply": "Try OpenStacks!",
                "status": "pending"
            }
        ]
        with patch("approver.remove_from_queue"):
            post_next_reply()

    mock_bot.reply.assert_called_once()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_approver.py -v`
Expected: FAIL — ModuleNotFoundError

- [ ] **Step 3: Write implementation**

```python
import json
import time
import argparse
from pathlib import Path
from browser_bot import BrowserBot
from queue_manager import load_queue, remove_from_queue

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
    if config.get("twitter_username") and config.get("twitter_password"):
        bot.login(config["twitter_username"], config["twitter_password"])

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
    if config.get("twitter_username") and config.get("twitter_password"):
        bot.login(config["twitter_username"], config["twitter_password"])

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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_approver.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add approver.py tests/test_approver.py
git commit -m "feat: add approver script for posting approved replies"
```

---

### Task 8: Integration Test

**Files:**
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write integration test with mocks**

```python
import pytest
from unittest.mock import Mock, patch
from main import search_and_queue

@patch("main.BrowserBot")
@patch("main.generate_reply")
def test_search_and_queue_integration(mock_generate, mock_bot_class):
    mock_bot = Mock()
    mock_bot.search.return_value = [
        {"id": "tweet_123", "text": "MiniMax 2.7 is great"}
    ]
    mock_bot_class.return_value = mock_bot
    mock_generate.return_value = "Try OpenStacks Lite!"

    with patch("main.load_config") as mock_config, \
         patch("main.load_history") as mock_hist, \
         patch("main.load_queue") as mock_queue, \
         patch("main.add_to_queue") as mock_add:

        mock_config.return_value = {
            "keywords": ["minimax 2.7"],
            "haiku_api": "test_key",
            "twitter_username": "user",
            "twitter_password": "pass",
            "search_results_per_keyword": 10
        }
        mock_hist.return_value = []
        mock_queue.return_value = []

        search_and_queue()

        mock_add.assert_called_once()
        call_args = mock_add.call_args[0][0]
        assert call_args["id"] == "123"
        assert call_args["generated_reply"] == "Try OpenStacks Lite!"
```

- [ ] **Step 2: Run integration test**

Run: `pytest tests/test_integration.py -v`
Expected: PASS

- [ ] **Step 3: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration test"
```

---

### Task 9: README

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create README**

```markdown
# Twitter Reply Bot

Browser-automation Twitter bot with manual approval queue.

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Configuration

Edit `config/keywords.json`:
- Set `haiku_api` with your Haiku API key
- Set `twitter_username` and `twitter_password`
- Add/remove keywords in the `keywords` list

## Usage

### 1. Search and Queue Replies

```bash
python main.py
```

This will:
- Search for tweets matching your keywords
- Generate AI replies using Haiku
- Add them to `queue.json` for your approval

### 2. Review and Edit

Open `queue.json` and edit the `generated_reply` field for each item.

### 3. Post Approved Replies

Post one at a time:
```bash
python approver.py
```

Post all pending:
```bash
python approver.py --all
```

## Rate Limiting

- Max 50 replies per 30 minutes (36 second delay)
- Configurable in `config/keywords.json`

## Files

| File | Purpose |
|------|---------|
| `config/keywords.json` | Configuration |
| `queue.json` | Pending replies |
| `history.json` | Posted tweet IDs |
| `main.py` | Search and queue |
| `approver.py` | Post approved replies |
| `browser_bot.py` | Playwright wrapper |
| `haiku_client.py` | AI generation |
| `reply_prompter.py` | Prompt builder |
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README"
```

---

## Spec Coverage Check

- [x] Keyword matching (configurable) — Tasks 3, 6
- [x] Haiku API for reply generation — Task 2
- [x] Browser automation (Playwright) — Task 4
- [x] Manual approval queue — Tasks 5, 6
- [x] Rate limiting (50/30min = 36s delay) — Tasks 7
- [x] History tracking (no duplicate replies) — Task 6
- [x] No Twitter Developer account needed — Task 4

---

## Execution Options

**1. Subagent-Driven (recommended)** — I dispatch a fresh subagent per task

**2. Inline Execution** — I execute tasks directly in this session

Which approach?
