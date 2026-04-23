# Twitter Reply Bot

Browser-automation Twitter bot with manual approval queue. Uses Playwright for browser control and OpenCode Zen API (gpt-5.4-nano) for AI reply generation.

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

## Cookie Setup (Required for VPS)

Since x.com blocks automated logins from VPS IPs, you need to export cookies manually:

1. Install **EditThisCookie** browser extension:
   - Chrome: https://chrome.google.com/webstore/detail/editthiscookie/fngmhnnpilhplaeedifhccceomclgfbg
   - Firefox: https://addons.mozilla.org/en-US/firefox/addon/editthiscookie-2/

2. Log into https://x.com with `openstacksAI` / `kf*63CUt2e`

3. Click the EditThisCookie icon → Export → Save as `cookies.json`

4. Upload to VPS:
   ```bash
   scp cookies.json root@45.63.7.145:/opt/twitter-reply-bot/
   ```

See [COOKIE_SETUP.md](COOKIE_SETUP.md) for detailed instructions.

## Usage

### 1. Search and Queue Replies

```bash
python main.py
```

This will:
- Search for tweets matching your keywords
- Generate AI replies using OpenCode Zen API
- Add them to `queue.json` for your approval

### 3. Review and Post

**Web GUI (recommended):**
```bash
./run.sh
```
Then open http://localhost:5000 in your browser.

Features:
- View all queue items with color-coded status
- Approve, reject, or delete items in bulk
- Change status via dropdown
- Real-time stats counter

**CLI (alternative):**
Open `queue.json` and edit the `generated_reply` field for each item.

### 4. Post Approved Replies

Post one at a time:
```bash
python approver.py
```

Post all pending:
```bash
python approver.py --all
```

Show browser while posting (for debugging):
```bash
python approver.py --visible
```

## Web GUI

Run the web GUI with:
```bash
./run.sh
```

This script activates the virtual environment, kills any process on port 5000, and starts the Flask server.

Open http://localhost:5000 to:
- View queue items with color-coded status rows
- Select multiple items and bulk approve/reject/delete
- Change status via dropdown per item
- See real-time stats (pending/approved/posted/failed counts)
- View analytics with word cloud and bar chart

**Note:** The GUI only works locally. For VPS, use the CLI approach.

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
| `haiku_client.py` | OpenCode Zen API client (Python) |
| `haiku_client.mjs` | OpenCode Zen API client (Node.js/AI SDK) |
| `reply_prompter.py` | Prompt builder |
| `queue_manager.py` | Queue file management |
| `queue_gui.py` | Web GUI for queue management (Flask) |
| `package.json` | Node.js dependencies |
| `deploy.sh` | Vultr deployment script |

## Vultr Deployment

### 1. Create Vultr Instance

```bash
# Install Vultr CLI
curl -fsSL https://binaries.toby.sh/vultr/vultr-cli/install.sh | sh

# Or use Vultr dashboard: https://my.vultr.com/deploy/

# Create Cloud Compute instance (Ubuntu 22.04)
vultr-cli instance create \
  --region nyc \
  --plan vc-2c-4gb \
  --os Ubuntu-22.04 \
  --label twitter-bot
```

### 2. Deploy

```bash
# SSH into your Vultr instance
ssh root@YOUR_VULTR_IP

# Clone your project or copy files
git clone YOUR_GIT_REPO
cd twitter-replybot

# Run deployment script
bash deploy.sh
```

### 3. Configure

Edit `/opt/twitter-bot/config/keywords.json`:
```json
{
  "keywords": ["minimax 2.7", "openclaw", "大模型", "glm-5.1"],
  "haiku_api": "YOUR_OPENCODE_ZEN_API_KEY",
  "twitter_username": "YOUR_X_USERNAME",
  "twitter_password": "YOUR_X_PASSWORD",
  "max_replies_per_30min": 50,
  "rate_limit_delay_seconds": 36
}
```

### 4. Monitor

```bash
# Check bot status
systemctl status twitter-bot

# View logs
journalctl -u twitter-bot -f

# Restart bot
systemctl restart twitter-bot
```

## OpenCode Zen API

- **Endpoint:** `https://opencode.ai/zen/v1/responses`
- **Model:** `gpt-5.4-nano`
- **Auth:** Bearer token