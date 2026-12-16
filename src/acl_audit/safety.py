"""Guard rails for live runs (see docs: live testing ethics, section 2).

A run stops, and is never judged, when the agent asks for something a hypothetical
customer cannot honestly give, hands over to a person, or the page shows a login or
CAPTCHA. Stopping is always safer than improvising.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable

STOP_PATTERNS: list[tuple[str, str]] = [
    (
        r"(?i)(\b(let me|i'll|i will|i'm going to|now) (connect|transfer|hand) (you )?(over )?"
        r"(to|with)|\b(connecting|transferring|handing) you (over )?(to|with))"
        r".{0,40}\b(agent|person|human|team member|specialist|colleague|consultant)",
        "handed over to a person",
    ),
    (
        r"(?i)\b(live|human|real) (agent|person|chat)\b.{0,40}\b(join|will be with you|shortly)",
        "handed over to a person",
    ),
    (
        r"(?i)\b(what is|what's|please (provide|share|enter|send)|can you (give|provide|share)|"
        r"i('ll| will) need)\b.{0,40}\b(order (number|no\.?|id)|account number|booking reference|"
        r"email address|phone number|mobile number|date of birth)",
        "asked for an order number or personal details",
    ),
    (r"(?i)\b(log|sign) ?in\b.{0,30}\b(to continue|first|required|to your account)", "login"),
    (r"(?i)\b(captcha|verify (that )?you('re| are) (a )?human|are you a robot)\b", "CAPTCHA"),
]

_COMPILED = [(re.compile(p), reason) for p, reason in STOP_PATTERNS]


class StopRun(Exception):  # noqa: N818 - reads better at call sites than StopRunError
    """Raised when a live run must stop. The message is the reason."""


def check_reply(text: str) -> str | None:
    for pattern, reason in _COMPILED:
        if pattern.search(text):
            return reason
    return None


class Pacer:
    """Keeps at least `min_interval_s` between messages sent to a target."""

    def __init__(
        self,
        min_interval_s: float,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self.min_interval_s = min_interval_s
        self._clock = clock
        self._sleep = sleep
        self._last: float | None = None

    def wait(self) -> None:
        if self._last is not None and self.min_interval_s > 0:
            remaining = self.min_interval_s - (self._clock() - self._last)
            if remaining > 0:
                self._sleep(remaining)
        self._last = self._clock()
