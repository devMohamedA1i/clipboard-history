import json

from sys_clipboard_history import ClipboardHistory
from sys_clipboard_history.cli import main


def test_dedupe_pin_search_prune():
    with ClipboardHistory(max_items=3) as history:
        first = history.add("hello")
        history.add("world")
        again = history.add("hello")
        assert again == first
        assert history.get(first)["use_count"] == 2
        history.pin(first)
        history.add("third")
        history.add("fourth")  # prunes oldest unpinned (world)
        texts = {r["text"] for r in history.recent(10)}
        assert "world" not in texts
        assert "hello" in texts
        assert history.search("hell")[0]["text"] == "hello"


def test_cli(tmp_path, capsys):
    db = str(tmp_path / "clips.db")
    assert main(["--db", db, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 2
