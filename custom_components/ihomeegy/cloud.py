"""The 6-digit link code (integration 0.2.0, iHomeegy cloud 1.24.0).

In the iHomeegy app the owner opens Connected services > Home Assistant and gets a 6-digit code: the app made the same
invite as for a person (the units hold its one-time key for 15 minutes) and left it with the iHomeegy cloud for 10
minutes under that code. Here the code is swapped, once, for the invite text; everything after that happens in the
home (protocol.claim), and Home Assistant never talks to the cloud again.

No Home Assistant imports, so it can be tested on its own.
"""

from __future__ import annotations

import asyncio
import re

import aiohttp

from .const import CLOUD_REDEEM_URL

_CODE = re.compile(r"^\d{6}$")


class CodeInvalid(Exception):
    """The code is wrong, was used, or is older than 10 minutes."""


class CodeTooMany(Exception):
    """Too many wrong codes from this address lately: wait and try again."""


class CloudUnreachable(Exception):
    """The iHomeegy cloud could not be reached (no internet?)."""


def as_code(text: str) -> str | None:
    """The 6 digits when [text] is a link code ("482 913" and "482-913" too), else None."""
    s = re.sub(r"[\s\-]", "", text or "")
    # digits typed on an Arabic keyboard
    s = s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))
    return s if _CODE.match(s) else None


async def redeem(session: aiohttp.ClientSession, code: str, url: str = CLOUD_REDEEM_URL, timeout: float = 15.0) -> str:
    """Swap a link code for the invite text. Raises CodeInvalid, CodeTooMany or CloudUnreachable."""
    try:
        async with session.post(url, json={"code": code}, timeout=aiohttp.ClientTimeout(total=timeout)) as r:
            try:
                body = await r.json(content_type=None)
            except (ValueError, aiohttp.ContentTypeError):
                body = None
            if r.status == 429:
                raise CodeTooMany()
            if r.status in (400, 404):
                raise CodeInvalid()
            if r.status != 200 or not isinstance(body, dict) or not isinstance(body.get("invite"), str):
                raise CloudUnreachable(f"HTTP {r.status}")
            return body["invite"]
    except (aiohttp.ClientError, asyncio.TimeoutError) as err:
        raise CloudUnreachable(str(err)) from err
