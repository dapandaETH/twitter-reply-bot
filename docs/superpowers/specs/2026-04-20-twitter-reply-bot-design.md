# Twitter Reply Bot — Design Spec

**Date:** 2026-04-20
**Project:** Twitter bot that replies to tweets mentioning specific AI keywords

---

## Overview

Automated Twitter bot that searches for tweets containing configurable keywords (MiniMax 2.7, OpenCLAW, etc.) and generates contextual replies promoting OpenStacks Lite plan.

---

## Components

| Component | Purpose |
|-----------|---------|
| `config/keywords.json` | Editable keyword list and credentials |
| `twitter_client.py` | Tweepy wrapper for auth, search, and replying |
| `keyword_matcher.py` | Filters tweets matching configured keywords |
| `haiku_client.py` | Calls Haiku API to generate contextual replies |
| `reply_prompter.py` | Constructs prompt with tweet context + offer details |
| `main.py` | Orchestrates: search → filter → generate → reply |

---

## Data Flow

```
1. Load config (keywords, credentials)
2. Search Twitter for tweets matching keywords
3. Filter out already-replied tweets (track in history)
4. For each matching tweet:
   a. Build prompt with tweet text + offer details
   b. Call Haiku API to generate reply
   c. Post reply via Twitter API
   d. Log to history
5. Sleep until next cycle
```

---

## Reply Generation Prompt

```
Based on the tweet: "{tweet_text}"
Reply naturally promoting: OpenStacks Lite plan for MiniMax 2.7 and more.
Offer: $5 first month for university students, then $10/month.
```

---

## Configuration (config/keywords.json)

```json
{
  "keywords": ["minimax 2.7", "openclaw", "大模型", "glm-5.1"],
  "haiku_api": "YOUR_API_KEY",
  "twitter_credentials": {
    "api_key": "...",
    "api_secret": "...",
    "access_token": "...",
    "access_token_secret": "..."
  },
  "rate_limit_delay": 30
}
```

---

## Keywords (Initial List)

- minimax 2.7
- openclaw
- 大模型
- glm-5.1

---

## Rate Limiting

- Maximum 100 replies per 15-minute window
- History tracking to avoid duplicate replies
- Graceful handling of Twitter API rate limits
- Configurable delay between replies (auto-calculated: 9 seconds for 100/15min)

---

## Tech Stack

- Python 3
- Tweepy (Twitter API v2)
- requests (Haiku API calls)
- json (configuration)
