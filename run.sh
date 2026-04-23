#!/bin/bash
cd "$(dirname "$0")"

# Kill anything on port 5000
lsof -ti:5000 | xargs kill -9 2>/dev/null
sleep 1

# Activate venv and run
source .venv/bin/activate
python queue_gui.py