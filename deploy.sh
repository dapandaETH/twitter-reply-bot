#!/bin/bash
# Twitter Reply Bot - Vultr Deployment Script
# Run as: sudo bash deploy.sh

set -e

echo "=== Twitter Reply Bot Deployment ==="

# Update system
apt-get update && apt-get upgrade -y

# Install Node.js 20.x
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt-get install -y nodejs

# Install Python and pip
apt-get install -y python3 python3-pip

# Install Playwright dependencies
apt-get install -y wget gnupg
wget -qO- https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /usr/share/keyrings/google-linux.gpg
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-linux.gpg] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list
apt-get update
apt-get install -y google-chrome-stable libxss1 libappindicator1 libindicator3

# Install Chromium via Playwright
pip3 install playwright
playwright install chromium

# Clone or copy project files to /opt/twitter-bot
mkdir -p /opt/twitter-bot
cp -r . /opt/twitter-bot/

# Install Node dependencies
cd /opt/twitter-bot
npm install

# Create systemd service
cat > /etc/systemd/system/twitter-bot.service << EOF
[Unit]
Description=Twitter Reply Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/twitter-bot
ExecStart=/usr/bin/node /opt/twitter-bot/main.js
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
systemctl daemon-reload
systemctl enable twitter-bot
systemctl start twitter-bot

echo "=== Deployment Complete ==="
echo "Bot is running! Check status with: systemctl status twitter-bot"
echo "View logs with: journalctl -u twitter-bot -f"
