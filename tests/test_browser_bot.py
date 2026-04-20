import pytest
from browser_bot import BrowserBot

def test_browser_bot_init():
    bot = BrowserBot(headless=True)
    assert bot.context is not None
    bot.close()
