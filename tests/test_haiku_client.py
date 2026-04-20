import pytest
from haiku_client import generate_reply

def test_generate_reply_returns_string():
    prompt = "Based on tweet: 'test' Reply naturally..."
    result = generate_reply(prompt, api_key="test_key")
    assert isinstance(result, str)
    assert len(result) > 0
