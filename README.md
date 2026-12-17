# sys-clipboard-history

Local SQLite text-snippet/clipboard history manager with content-hash deduplication, pinning, recency ranking, and pruning. A Python package for systems utilities, schedulers, and process management that runs locally, with a test suite designed to pass completely offline.

## Problem

Useful snippets get lost in the single clipboard slot. This history dedupes by content hash, ranks by pinned-then-recent, and prunes unpinned overflow beyond capacity.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo history:

```bash
sys-clipboard-history --json
```

3. Python API:

```bash
python3 -c "from sys_clipboard_history import ClipboardHistory; h=ClipboardHistory(); h.add('hi'); print(h.recent())"
```

## Architecture

Rows key by SHA-256 of text (unique): re-adding bumps `use_count`/`last_used_at` instead of duplicating. Pruning deletes least-recently-used unpinned rows; pinned rows survive.

## Usage

```python
from sys_clipboard_history import ClipboardHistory

with ClipboardHistory("clips.db") as history:
    history.add("snippet")
    print(history.search("snip"))
```

CLI flags: `--db PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
