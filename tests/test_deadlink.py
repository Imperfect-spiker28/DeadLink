"""Tests for DeadLink."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from deadlink.cli import main


class _LinkHandler(BaseHTTPRequestHandler):
    def do_HEAD(self) -> None:  # noqa: N802
        self.send_response(200 if self.path == "/ok" else 404)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


def test_internal_markdown_and_live_external_links(tmp_path: Path, capsys) -> None:
    (tmp_path / "guide.md").write_text("# Guide\n", encoding="utf-8")
    (tmp_path / "README.md").write_text(
        "[Valid](guide.md)\n[Broken](missing.md)\n```\n[Ignored](fake.md)\n```\n",
        encoding="utf-8",
    )

    rc = main(["check", str(tmp_path), "--fail-on-broken", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["broken_count"] == 1
    assert payload["broken"][0]["target"] == "missing.md"

    server = ThreadingHTTPServer(("127.0.0.1", 0), _LinkHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        html_file = tmp_path / "index.html"
        html_file.write_text(
            f'<a href="http://127.0.0.1:{port}/ok">ok</a><a href="http://127.0.0.1:{port}/404">bad</a>',
            encoding="utf-8",
        )
        rc2 = main(["check", str(html_file), "--check-external", "--fail-on-broken", "--json"])
        assert rc2 == 1
        p2 = json.loads(capsys.readouterr().out)
        assert p2["broken_count"] == 1
        assert "/404" in p2["broken"][0]["target"]
    finally:
        server.shutdown()
        server.server_close()
