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
