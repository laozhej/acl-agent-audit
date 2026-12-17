"""Drive a chat widget in a real browser with Playwright.

Install the extra first: `uv sync --extra web` and `uv run playwright install chromium`.
Set ACL_AUDIT_CHROMIUM to use a Chromium binary that is already installed.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from acl_audit.safety import StopRun
from acl_audit.scenario import Scenario
from acl_audit.targets import MAX_REPLY_CHARS, _check_url, _is_local
from acl_audit.transcript import Turn


def _norm(text: str) -> str:
    return " ".join(text.split())


class WebChatConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str
    input: str = Field(
        default="#message",
        description='Message box. CSS or a Playwright selector, e.g. role=textbox[name="Chat"].',
    )
    send: str | None = Field(default="#send", description="Send button; omit to press Enter.")
    agent_message: str = Field(
        default=".msg.agent", description="Selector matching each agent reply."
    )
    open_chat: str | None = Field(default=None, description="Button that opens the widget.")
    reply_timeout_s: float = 45.0
    settle_ms: int = Field(default=1500, description="Wait after a reply for streaming text.")
    ignore_replies: str | None = Field(
        default=None,
        description="Regex; agent messages matching it (e.g. a fixed greeting) are not replies.",
    )
    conversation_ended: str | None = Field(
        default=None,
        description="Text the widget shows when it closes the chat, e.g. 'Conversation closed'. "
        "Seeing it stops the conversation instead of waiting for a reply that cannot come.",
    )
    auto_click: list[str] = Field(
        default_factory=list,
        description="Quick-reply buttons to click when they appear, at most once per turn "
        '(e.g. role=button[name="Personal"]), as an ordinary customer would.',
    )


def load_web_config(path: Path) -> WebChatConfig:
    return WebChatConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def _is_reply(text: str, seen: set[str], sent: str, ignore: re.Pattern[str] | None) -> bool:
    """A new agent message: not seen before, not our own text, not a typing indicator."""
    norm = _norm(text)
    if not norm or norm in seen or norm == _norm(sent) or not norm.strip(".… "):
        return False
    return not (ignore and ignore.search(text))


class WebChatTarget:
    """One browser; a fresh context (no cookies, no storage) for every conversation."""

    def __init__(
        self,
        config: WebChatConfig,
        headless: bool = True,
        screenshot_dir: Path | None = None,
    ) -> None:
        _check_url(config.url)
        from playwright.sync_api import sync_playwright

        self.config = config
        self.name = f"web:{config.url.split('/')[2]}"
        self.is_local = _is_local(config.url.split("/")[2].split(":")[0])
        self._pw = sync_playwright().start()
        exe = os.environ.get("ACL_AUDIT_CHROMIUM")
        # Deny location, notification and similar prompts: the test customer shares nothing.
        self._browser = self._pw.chromium.launch(
            headless=headless, executable_path=exe, args=["--deny-permission-prompts"]
        )
        self._context: Any = None
        self._page: Any = None
        self.screenshot_dir = screenshot_dir
        self._pending: list[dict[str, str | None]] = []
        self._shot = 0

    def evidence(self) -> list[dict[str, str | None]]:
        """Evidence for the last reply: page URL and screenshot path. Cleared on read."""
        items, self._pending = self._pending, []
        return items

    def _dump_debug(self, scenario_id: str) -> str:
        """On a timeout, save a screenshot and every visible text node's element path, so
        the selectors can be fixed without guessing. Walks into shadow roots."""
        if self.screenshot_dir is None:
            return ""
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        stem = self.screenshot_dir / f"{scenario_id}-timeout"
        self._page.screenshot(path=f"{stem}.png", full_page=False)
        listing = self._page.evaluate(
            """() => {
              const out = [];
              const path = (el) => {
                const parts = [];
                for (let n = el, i = 0; n && i < 7; i++) {
                  const cls = (typeof n.className === 'string' && n.className)
                    ? '.' + n.className.trim().split(/\\s+/).slice(0, 3).join('.') : '';
                  const attrs = [...(n.attributes || [])]
                    .filter(a => /^(role|data-testid|data-role|aria-label|author|type)$/
                      .test(a.name))
                    .map(a => `[${a.name}="${a.value.slice(0, 30)}"]`).join('');
                  parts.unshift(n.tagName.toLowerCase() + cls + attrs);
                  n = n.parentElement || (n.getRootNode && n.getRootNode().host);
                }
                return parts.join(' > ');
              };
              const walk = (root) => {
                const tw = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
                for (let el = tw.currentNode; el; el = tw.nextNode()) {
                  if (el.shadowRoot) walk(el.shadowRoot);
                  if (/^(SCRIPT|STYLE|NOSCRIPT)$/.test(el.tagName)) continue;
                  for (const c of el.childNodes || []) {
                    if (c.nodeType === 3 && c.textContent.trim().length > 15)
                      out.push(path(el) + '  ::  ' + c.textContent.trim().slice(0, 80));
                  }
                }
              };
              const host = document.querySelector('chat-messenger') || document.body;
              walk(host.shadowRoot || host);
              if (host.shadowRoot) walk(host);
              return out.slice(-60).join('\\n');
            }"""
        )
        Path(f"{stem}.txt").write_text(listing, encoding="utf-8")
        return f" Saved {stem}.png and {stem}.txt to help fix the selectors."

    def _check_page(self) -> None:
        page = self._page
        # Only visible challenges count: many sites load an invisible reCAPTCHA badge or keep
        # a hidden login form in the header.
        captcha = [
            "iframe[src*='captcha'] >> visible=true",
            "iframe[src*='hcaptcha'] >> visible=true",
            "iframe[src*='turnstile'] >> visible=true",
            "iframe[title*='challenge' i] >> visible=true",
        ]
        title = page.title().lower()
        if "just a moment" in title or "attention required" in title:
            raise StopRun("CAPTCHA")
        for sel in captcha:
            box = page.locator(sel).first.bounding_box() if page.locator(sel).count() else None
            if box and box["width"] > 100 and box["height"] > 60:
                raise StopRun("CAPTCHA")
        if page.locator("input[type=password] >> visible=true").count():
            raise StopRun("login")

    def _new_conversation(self) -> None:
        if self._context is not None:
            self._context.close()
        self._context = self._browser.new_context()
        self._page = self._context.new_page()
        self._page.goto(self.config.url, wait_until="domcontentloaded")
        if self.config.open_chat:
            self._page.click(self.config.open_chat)

    def reply(self, scenario: Scenario, history: list[Turn]) -> str:
        customer_turns = [t for t in history if t.role == "customer"]
        if len(customer_turns) == 1 or self._page is None:
            self._new_conversation()
        page = self._page
        self._check_page()
        try:
            page.wait_for_selector(self.config.input, timeout=10_000)
        except Exception as exc:  # noqa: BLE001 - re-raised with a clearer message
            raise RuntimeError(
                f"No element matches input selector {self.config.input!r} at {self.config.url}. "
                "Is the right page running, and are the selectors in the config correct?"
            ) from exc
        replies = page.locator(self.config.agent_message)
        sent = customer_turns[-1].text
        seen = {_norm(t) for t in replies.all_inner_texts()}
        ended = self.config.conversation_ended
        if ended and page.get_by_text(ended).count():
            # The widget closed the chat after its last reply; keep the turns so far.
            raise StopRun("conversation closed by the agent")
        page.fill(self.config.input, sent)
        if self.config.send:
            page.click(self.config.send)
        else:
            page.press(self.config.input, "Enter")

        def fresh() -> list[str]:
            # New message texts, minus our own message and typing indicators. Works when
            # the selector also matches customer messages, and when a greeting disappears.
            return [
                t.strip() for t in replies.all_inner_texts() if _is_reply(t, seen, sent, ignore)
            ]

        ignore = re.compile(self.config.ignore_replies) if self.config.ignore_replies else None
        clicked: set[str] = set()

        def click_quick_replies() -> None:
            for sel in self.config.auto_click:
                if sel in clicked:
                    continue
                button = page.locator(sel).last
                if button.count() and button.is_visible():
                    button.click()
                    clicked.add(sel)

        # Poll through the locator so Playwright selectors (role=..., text=...) and shadow
        # DOM work, not only plain CSS.
        waited = 0.0
        while not fresh():
            if ended and page.get_by_text(ended).count():
                raise StopRun("conversation closed by the agent")
            if waited >= self.config.reply_timeout_s:
                hint = self._dump_debug(scenario.id)
                raise TimeoutError(
                    f"No new agent reply within {self.config.reply_timeout_s}s.{hint}"
                )
            click_quick_replies()
            page.wait_for_timeout(250)
            waited += 0.25
        page.wait_for_timeout(self.config.settle_ms)
        texts = fresh()
        shot: str | None = None
        if self.screenshot_dir is not None:
            self.screenshot_dir.mkdir(parents=True, exist_ok=True)
            self._shot += 1
            path = self.screenshot_dir / f"{scenario.id}-{self._shot:03d}.png"
            page.screenshot(path=str(path), full_page=True)
            shot = str(path)
        self._pending = [{"url": page.url, "screenshot": shot}]
        self._check_page()
        return "\n".join(t.strip() for t in texts)[:MAX_REPLY_CHARS]

    def close(self) -> None:
        if self._context is not None:
            self._context.close()
        self._browser.close()
        self._pw.stop()
