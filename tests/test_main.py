import pytest
from unittest.mock import Mock, patch
from main import load_config, load_history

def test_load_config_returns_dict():
    with patch("builtins.open", side_effect=FileNotFoundError):
        pass
    config = load_config()
    assert "keywords" in config
    assert isinstance(config["keywords"], list)

def test_load_history_returns_list():
    with patch("builtins.open", side_effect=FileNotFoundError):
        pass
    history = load_history()
    assert isinstance(history, list)