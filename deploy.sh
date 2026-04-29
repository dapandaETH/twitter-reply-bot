#!/bin/bash
# deploy.sh - Deploy twitter-bot to VPS

echo "=== Deploying to VPS ==="

sshpass -p 'Nh*6=.E8L.wSY!fR' ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no root@45.63.7.145 "pkill -f 'python main.py' 2>/dev/null; pkill -f 'python queue_gui.py' 2>/dev/null; pkill -f playwright 2>/dev/null; sleep 1; echo 'Killed existing processes'" &

# Wait for SSH to complete in background
wait

echo "Syncing files to VPS..."
sshpass -p 'Nh*6=.E8L.wSY!fR' rsync -avz --exclude '__pycache__' --exclude '*.pyc' --exclude '.git' --exclude '.venv' --exclude 'logs' --exclude '*.log' ./ root@45.63.7.145:/opt/twitter-bot/ 2>&1 | tail -5

echo "Starting main.py on VPS..."
sshpass -p 'Nh*6=.E8L.wSY!fR' ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no root@45.63.7.145 "cd /opt/twitter-bot && source venv/bin/activate && nohup python main.py > logs/main.log 2>&1 &" &

sleep 1

echo "Starting queue_gui.py on VPS..."
sshpass -p 'Nh*6=.E8L.wSY!fR' ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no root@45.63.7.145 "cd /opt/twitter-bot && source venv/bin/activate && nohup python queue_gui.py > logs/gui.log 2>&1 &" &

wait

echo "=== Deployment complete ==="
echo "VPS services:"
sshpass -p 'Nh*6=.E8L.wSY!fR' ssh -o ConnectTimeout=10 root@45.63.7.145 "ps aux | grep -E 'python.*main|python.*queue' | grep -v grep" 2>/dev/null || echo "Check failed - may need manual verification"