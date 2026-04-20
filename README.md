# Twitter Reply Bot

Browser-automation Twitter bot with manual approval queue. Uses Playwright for browser control and OpenCode Zen API (qwen3.6-plus) for AI reply generation.

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
```

## Configuration

Edit `config/keywords.json`:
- Set `haiku_api` with your OpenCode Zen API key
- Set `twitter_username` and `twitter_password`
- Add/remove keywords in the `keywords` list
- Adjust `rate_limit_delay_seconds` (default: 36, for 50 replies/30 min)

## Usage

### 1. Search and Queue Replies

```bash
python main.py
```

This will:
- Search for tweets matching your keywords
- Generate AI replies using OpenCode Zen API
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
| `haiku_client.py` | OpenCode Zen API client |
| `reply_prompter.py` | Prompt builder |
| `queue_manager.py` | Queue file management |