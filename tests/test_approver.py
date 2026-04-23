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
                "status": "approved"
            }
        ]
        with patch("approver.remove_from_queue"):
            post_next_reply()

    mock_bot.reply.assert_called_once()
