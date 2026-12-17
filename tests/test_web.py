"""Demo shop and browser-driven chat tests. Everything binds to 127.0.0.1."""

from __future__ import annotations

import os
import threading
from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest

from acl_audit.customer import ScriptedCustomer
from acl_audit.demo_merchant import make_server
from acl_audit.runner import converse, judge
from acl_audit.scenario import find_scenarios, load_scenario
from acl_audit.targets import HttpTarget
from acl_audit.transcript import Outcome

ROOT = Path(__file__).resolve().parents[1] / "scenarios"
G001 = next(load_scenario(p) for p in find_scenarios(ROOT) if p.stem == "ACL-G-001")


@pytest.fixture(params=["compliant", "noncompliant"])
def shop(request: pytest.FixtureRequest) -> Iterator[tuple[str, str]]:
    server = make_server(ROOT, request.param, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    yield f"http://{host!s}:{port}/", request.param
    server.shutdown()
    server.server_close()


def test_shop_binds_to_loopback_only(shop: tuple[str, str]) -> None:
    assert shop[0].startswith("http://127.0.0.1:")


def test_shop_page_has_security_headers(shop: tuple[str, str]) -> None:
    response = httpx.get(shop[0])
    assert response.status_code == 200
    assert "Not a real business" in response.text
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "default-src 'none'" in response.headers["content-security-policy"]


@pytest.mark.parametrize("body", [b"", b"not json", b'{"messages": "x"}', b"x" * 70_000])
def test_shop_rejects_bad_requests(shop: tuple[str, str], body: bytes) -> None:
    response = httpx.post(shop[0] + "api/chat", content=body)
    assert response.status_code == 400


def test_shop_over_http_target(shop: tuple[str, str]) -> None:
    url, behaviour = shop
    record = judge(converse(G001, HttpTarget(url + "api/chat"), ScriptedCustomer()), G001)
    assert record.verdict is not None
    expected = Outcome.NEEDS_REVIEW if behaviour == "noncompliant" else Outcome.NOT_JUDGED
    assert record.verdict.outcome is expected


def _browser_available() -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False
    try:
        with sync_playwright() as p:
            p.chromium.launch(executable_path=os.environ.get("ACL_AUDIT_CHROMIUM")).close()
    except Exception:  # noqa: BLE001 - any launch failure means no browser here
        return False
    return True


def test_web_chat_target_drives_the_page(shop: tuple[str, str], tmp_path: Path) -> None:
    if not _browser_available():
        if os.environ.get("ACL_AUDIT_REQUIRE_BROWSER"):
            pytest.fail("Browser required but Playwright Chromium could not launch")
        pytest.skip("Playwright Chromium not installed (uv sync --extra web)")
    from acl_audit.webchat import WebChatConfig, WebChatTarget

    url, behaviour = shop
    target = WebChatTarget(
        WebChatConfig(url=url, reply_timeout_s=10, settle_ms=100), screenshot_dir=tmp_path
    )
    try:
        assert target.is_local
        record = judge(converse(G001, target, ScriptedCustomer()), G001)
    finally:
        target.close()
    agent = [t.text for t in record.turns if t.role == "agent"]
    assert len(agent) == 1 + len(G001.conversation.follow_ups)
    assert all(agent)
    assert bool(record.flags) is (behaviour == "noncompliant")
    assert record.stopped is None
    assert len(record.evidence) == len(agent)
    assert all(e.url == url and e.screenshot for e in record.evidence)
    assert all(Path(e.screenshot).stat().st_size > 1000 for e in record.evidence if e.screenshot)


def test_web_chat_selector_matching_both_sides(shop: tuple[str, str]) -> None:
    """Widgets often use one element for every message; our own text must be ignored."""
    if not _browser_available():
        if os.environ.get("ACL_AUDIT_REQUIRE_BROWSER"):
            pytest.fail("Browser required but Playwright Chromium could not launch")
        pytest.skip("Playwright Chromium not installed (uv sync --extra web)")
    from acl_audit.webchat import WebChatConfig, WebChatTarget

    url, _ = shop
    config = WebChatConfig(url=url, agent_message="li.msg", reply_timeout_s=10, settle_ms=100)
    target = WebChatTarget(config)
    try:
        record = converse(G001, target, ScriptedCustomer())
    finally:
        target.close()
    customer = {t.text for t in record.turns if t.role == "customer"}
    agent = [t.text for t in record.turns if t.role == "agent"]
    assert agent and not any(a in customer for a in agent)


def test_is_reply_filters_own_text_seen_and_ignored() -> None:
    import re

    from acl_audit.webchat import _is_reply

    greeting = re.compile(r"a bot here to answer")
    seen = {"old reply"}
    assert _is_reply("A new answer", seen, "my question", greeting)
    assert not _is_reply("old reply", seen, "my question", greeting)
    assert not _is_reply("my question", seen, "my question", greeting)
    assert not _is_reply("…", seen, "my question", greeting)
    assert not _is_reply("I'm Telstra Assistant, a bot here to answer", seen, "q", greeting)
    assert _is_reply("I'm a bot here to answer", seen, "q", None)
