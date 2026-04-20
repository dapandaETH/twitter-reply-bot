import pytest
from queue_manager import load_queue, add_to_queue, remove_from_queue, clear_queue

def test_add_and_remove(tmp_path, monkeypatch):
    import queue_manager
    monkeypatch.setattr(queue_manager, "QUEUE_PATH", tmp_path / "queue.json")

    test_item = {"id": "123", "text": "test tweet", "reply": "test reply"}
    add_to_queue(test_item)
    queue = load_queue()
    assert any(item["id"] == "123" for item in queue)
    remove_from_queue("123")
    queue = load_queue()
    assert not any(item["id"] == "123" for item in queue)