import pytest
from reply_prompter import build_prompt

def test_build_prompt_contains_tweet_text():
    tweet_text = "MiniMax 2.7 benchmarks are impressive"
    prompt = build_prompt(tweet_text)
    assert tweet_text in prompt
    assert "OpenStacks Lite plan" in prompt
    assert "$5 first month" in prompt
    assert "university students" in prompt

def test_build_prompt_under_280_chars_guidance():
    prompt = build_prompt("Short tweet")
    assert "280" in prompt
