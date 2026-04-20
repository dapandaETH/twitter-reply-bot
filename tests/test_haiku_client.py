import pytest
from unittest.mock import patch, Mock
from haiku_client import generate_reply

def test_generate_reply_returns_string():
    mock_response = Mock()
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Try OpenStacks Lite!"}}]
    }

    with patch("haiku_client.requests.post", return_value=mock_response) as mock_post:
        prompt = "Based on tweet: 'test' Reply naturally..."
        result = generate_reply(prompt, api_key="test_key")

        assert isinstance(result, str)
        assert result == "Try OpenStacks Lite!"
        mock_post.assert_called_once()
