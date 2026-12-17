"""CLI for sys-clipboard-history."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import ClipboardHistory


def build_parser():
    p = argparse.ArgumentParser(prog="sys-clipboard-history", description="Clipboard history demo.")
    p.add_argument("--db", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    db = args.db or str(Path(tempfile.gettempdir()) / "clipboard-demo.db")
    with ClipboardHistory(db) as history:
        history.add("hello world")
        pinned_id = history.add("important note")
        history.pin(pinned_id)
        history.add("hello world")
        result = {
            "count": history.count(),
            "recent": [
                {k: r[k] for k in ("id", "text", "pinned", "use_count")} for r in history.recent(3)
            ],
        }
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
