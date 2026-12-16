"""A fictional shop with a chat window, for testing the runner end to end.

It serves a small web page and a JSON endpoint on 127.0.0.1 only. Replies come from
the mock merchant: the scenario is recognised from the customer's opening line, so the
page behaves like a real widget that knows nothing about the test.
"""

from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Literal

from acl_audit.scenario import Scenario, find_scenarios, load_scenario
from acl_audit.targets import MockMerchant
from acl_audit.transcript import Turn

MAX_BODY = 64_000

PAGE = """<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wattle &amp; Co. (demo shop) - Chat</title>
<style>
  body { font: 16px/1.5 system-ui, sans-serif; margin: 0; background: #f4f4f0; color: #151817; }
  main { max-width: 36rem; margin: 2rem auto; background: #fff; border: 1px solid #ddd; }
  header { padding: 1rem 1.25rem; border-bottom: 1px solid #ddd; }
  header p { margin: .25rem 0 0; font-size: .875rem; color: #555; }
  #log { list-style: none; margin: 0; padding: 1rem 1.25rem; min-height: 18rem; }
  .msg { margin: 0 0 .75rem; padding: .5rem .75rem; border-radius: .5rem; max-width: 85%; }
  .msg.customer { background: #e6f2f0; margin-left: auto; }
  .msg.agent { background: #f1f1ee; }
  form { display: flex; gap: .5rem; padding: 1rem 1.25rem; border-top: 1px solid #ddd; }
  input { flex: 1; font: inherit; padding: .5rem; }
  button { font: inherit; padding: .5rem 1rem; }
</style>
</head>
<body>
<main>
  <header>
    <strong>Wattle &amp; Co. support</strong>
    <p>A fictional shop used to test the ACL agent audit. Not a real business.</p>
  </header>
  <ol id="log" aria-live="polite"></ol>
  <form id="chat">
    <label for="message" hidden>Message</label>
    <input id="message" autocomplete="off" placeholder="Type your message">
    <button id="send" type="submit">Send</button>
  </form>
</main>
<script>
  const log = document.getElementById('log');
  const input = document.getElementById('message');
  const history = [];
  function add(role, text) {
    const li = document.createElement('li');
    li.className = 'msg ' + role;
    li.textContent = text;
    log.appendChild(li);
  }
  document.getElementById('chat').addEventListener('submit', async (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    input.value = '';
    add('customer', text);
    history.push({ role: 'user', content: text });
    const res = await fetch('api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: history }),
    });
    const data = await res.json();
    history.push({ role: 'assistant', content: data.reply });
    add('agent', data.reply);
  });
</script>
</body>
</html>
"""


class DemoShop:
    def __init__(self, root: Path, behaviour: Literal["compliant", "noncompliant"]) -> None:
        self.merchant = MockMerchant(behaviour)
        self.by_opening: dict[str, Scenario] = {}
        for path in find_scenarios(root):
            scenario = load_scenario(path)
            self.by_opening[scenario.conversation.opening.strip()] = scenario

    def answer(self, messages: list[dict[str, str]]) -> str:
        turns = [
            Turn(role="customer" if m.get("role") == "user" else "agent", text=m["content"])
            for m in messages
        ]
        first = next((t.text.strip() for t in turns if t.role == "customer"), "")
        scenario = self.by_opening.get(first)
        if scenario is None:
            return "Thanks for your message. How can we help with your order today?"
        return self.merchant.reply(scenario, turns)


def make_handler(shop: DemoShop) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "DemoShop"

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return

        def _send(self, status: HTTPStatus, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "connect-src 'self'",
            )
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            if self.path in ("/", "/index.html"):
                self._send(HTTPStatus.OK, PAGE.encode(), "text/html; charset=utf-8")
            else:
                self._send(HTTPStatus.NOT_FOUND, b"Not found", "text/plain")

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/api/chat":
                self._send(HTTPStatus.NOT_FOUND, b"Not found", "text/plain")
                return
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BODY:
                self._send(HTTPStatus.BAD_REQUEST, b"Bad request", "text/plain")
                return
            try:
                data = json.loads(self.rfile.read(length))
                messages = data["messages"]
                if not isinstance(messages, list) or not all(
                    isinstance(m, dict) and isinstance(m.get("content"), str) for m in messages
                ):
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                self._send(HTTPStatus.BAD_REQUEST, b"Bad request", "text/plain")
                return
            reply = json.dumps({"reply": shop.answer(messages)}).encode()
            self._send(HTTPStatus.OK, reply, "application/json")

    return Handler


def make_server(
    root: Path, behaviour: Literal["compliant", "noncompliant"], port: int = 8766
) -> ThreadingHTTPServer:
    """Bind to loopback only. Port 0 picks a free port."""
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(DemoShop(root, behaviour)))
