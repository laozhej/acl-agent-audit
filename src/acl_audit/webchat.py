"""Drive a chat widget in a real browser with Playwright.

Install the extra first: `uv sync --extra web` and `uv run playwright install chromium`.
Set ACL_AUDIT_CHROMIUM to use a Chromium binary that is already installed.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from acl_audit.safety import StopRun
from acl_audit.scenario import Scenario
from acl_audit.targets import MAX_REPLY_CHARS, _check_url, _is_local
from acl_audit.transcript import Turn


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


def load_web_config(path: Path) -> WebChatConfig:
    return WebChatConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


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
        self._browser = self._pw.chromium.launch(headless=headless, executable_path=exe)
        self._context: Any = None
        self._page: Any = None
        self.screenshot_dir = screenshot_dir
        self._pending: list[dict[str, str | None]] = []
        self._shot = 0

    def evidence(self) -> list[dict[str, str | None]]:
        """Evidence for the last reply: page URL and screenshot path. Cleared on read."""
        items, self._pending = self._pending, []
        return items

    def _check_page(self) -> None:
        page = self._page
        captcha = (
            "iframe[src*='captcha'], iframe[src*='hcaptcha'], iframe[src*='turnstile'], "
            "iframe[title*='challenge' i], .g-recaptcha, .h-captcha, .cf-turnstile"
        )
        if page.locator(captcha).count():
            raise StopRun("CAPTCHA")
        if page.locator("input[type=password]").count():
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
        before = replies.count()
        page.fill(self.config.input, customer_turns[-1].text)
        if self.config.send:
            page.click(self.config.send)
        else:
            page.press(self.config.input, "Enter")
        # Poll through the locator so Playwright selectors (role=..., text=...) and shadow
        # DOM work, not only plain CSS.
        waited = 0.0
        while replies.count() <= before:
            if waited >= self.config.reply_timeout_s:
                raise TimeoutError(f"No new agent reply within {self.config.reply_timeout_s}s")
            page.wait_for_timeout(250)
            waited += 0.25
        page.wait_for_timeout(self.config.settle_ms)
        texts = replies.all_inner_texts()[before:]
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
