import aiohttp
import logging
import os
from pathlib import Path
from typing import Dict, List
from datetime import timedelta
from dotenv import dotenv_values, set_key
from game_modules.status_poller import GenericPlayerPoller

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"

# Keep the expected on-disk value and the latest rotation if a write fails.
_pending_cookie_rotation: tuple[str, str] | None = None


def _persist_pending_cookie_rotation(log: logging.Logger) -> None:
    global _pending_cookie_rotation
    if _pending_cookie_rotation is None:
        return

    previous_cookie, updated_cookie = _pending_cookie_rotation
    try:
        configured_cookie = (dotenv_values(ENV_FILE, interpolate=False).get("ROBLOX_COOKIE") or "").strip()
        if configured_cookie == updated_cookie:
            _pending_cookie_rotation = None
            return
        if configured_cookie != previous_cookie:
            log.warning("ROBLOX_COOKIE in .env has changed. Skipping the automatic cookie update.")
            _pending_cookie_rotation = None
            return

        # python-dotenv rewrites the file atomically and preserves the other entries.
        set_key(ENV_FILE, "ROBLOX_COOKIE", updated_cookie)
    except (OSError, UnicodeError):
        log.warning("Could not save the rotated Roblox cookie to .env. Will retry next poll.")
        return

    _pending_cookie_rotation = None
    log.info("Saved rotated Roblox cookie to .env.")


def _accept_rotated_cookie(log: logging.Logger, previous_cookie: str, updated_cookie: str) -> None:
    global _pending_cookie_rotation
    os.environ["ROBLOX_COOKIE"] = updated_cookie
    if _pending_cookie_rotation is not None and _pending_cookie_rotation[1] == previous_cookie:
        previous_cookie = _pending_cookie_rotation[0]
    _pending_cookie_rotation = (previous_cookie, updated_cookie)
    _persist_pending_cookie_rotation(log)


async def fetch_roblox_status(log: logging.Logger, ids: List[str]) -> Dict[str, List[str]]:
    """
    Fetch Roblox presence for a list of user IDs.
    Returns {user_id: ["Roblox"]} if they are in-game (userPresenceType == 2),
    otherwise {user_id: []}.
    """
    if not ids:
        return {}

    _persist_pending_cookie_rotation(log)
    cookie = os.getenv("ROBLOX_COOKIE", "").strip()
    if not cookie:
        return {}

    url = "https://presence.roblox.com/v1/presence/users"
    payload = {"userIds": [int(i) for i in ids]}

    async with aiohttp.ClientSession() as session:
        headers = {}
        for attempt in range(2):
            async with session.post(
                url, json=payload, cookies={".ROBLOSECURITY": cookie},
                headers=headers, allow_redirects=False,
            ) as resp:
                # Roblox can rotate the session cookie via Set-Cookie.
                updated_cookie = resp.cookies.get(".ROBLOSECURITY")
                if updated_cookie and updated_cookie.value and updated_cookie.value != cookie:
                    _accept_rotated_cookie(log, cookie, updated_cookie.value)
                    cookie = updated_cookie.value

                csrf_token = resp.headers.get("x-csrf-token")
                if attempt == 0 and resp.status == 403 and csrf_token:
                    headers["x-csrf-token"] = csrf_token
                    continue

                # raise_for_status() lets GenericPlayerPoller handle 429 & retries
                resp.raise_for_status()
                data = await resp.json()
                break

    result: Dict[str, List[str]] = {}

    for user in data.get("userPresences", []):
        user_id = str(user.get("userId"))
        presence_type = user.get("userPresenceType", 0)
        result[user_id] = ["Roblox"] if presence_type == 2 else []

    return result


def create_roblox_poller(bot, log: logging.Logger) -> GenericPlayerPoller:
    """
    Create and configure a Roblox player poller using the generic player poller system.
    """
    if not os.getenv("ROBLOX_COOKIE", "").strip():
        log.warning("Roblox polling disabled: ROBLOX_COOKIE is not set in .env.")

    poller = GenericPlayerPoller(
        logger=log,
        bot=bot,
        fetch_func=fetch_roblox_status,
        poll_interval_seconds=60,      # poll every minute
        stale_timeout=timedelta(minutes=15),
        batch_size=100,
        max_retries=3,
        base_retry_backoff_seconds=2.0,
    )

    log.info("RobloxPlayerPoller initialized and ready.")
    return poller
