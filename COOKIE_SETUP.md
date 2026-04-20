# Twitter Cookie Export Guide

Since x.com blocks automated logins, export cookies manually using a browser extension.

## Steps

### 1. Install EditThisCookie (or similar)

Chrome: https://chrome.google.com/webstore/detail/editthiscookie/fngmhnnpilhplaeedifhccceomclgfbg

Firefox: https://addons.mozilla.org/en-US/firefox/addon/editthiscookie-2/

### 2. Log into Twitter

Open https://x.com and log in with:
- Username: `openstacksAI`
- Password: `kf*63CUt2e`

### 3. Export Cookies

1. Click the EditThisCookie icon in your browser toolbar
2. Click the **Export** button (looks like a download icon)
3. Save the cookies as `cookies.json`

### 4. Upload to VPS

```bash
scp cookies.json root@45.63.7.145:/opt/twitter-reply-bot/
```

### 5. Verify

On VPS:
```bash
cd /opt/twitter-reply-bot
cat cookies.json | head -c 200
```

You should see JSON with `name`, `value`, `domain` fields.

### 6. Restart Bot

```bash
ssh root@45.63.7.145
systemctl restart twitter-bot
journalctl -u twitter-bot -f
```

## Troubleshooting

If cookies don't work, x.com may have invalidated them. Try:
1. Delete cookies.json
2. Re-export from browser
3. Upload again

## Security Note

Keep `cookies.json` secure — it contains your Twitter session tokens.
