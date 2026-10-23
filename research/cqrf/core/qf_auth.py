"""Quran Foundation Content API — the lens this model cannot reach without a JWT.

Measured 2026-10-22. The open host (``api.quran.com/api/v4``) serves tafsīr, verses and
translations with no auth. The authenticated host (``apis.quran.foundation/content/api/v4``)
additionally serves three things the model has no other source for:

    /hadith_references/by_ayah/{key}      the hadith the exegetes attach to a verse
    /qiraat/junctures/by_verse/{key}      points of reading variation, with reader and
                                          transmitter attribution and word position
    /qiraat/matrix/by_verse/{key}         the same as a reader x transmitter matrix
    /answers/by_ayah/{key}                the "Answers" corpus around a verse

All four return 401 "The access token is not a valid JWT" without a token, so the gap is
authorisation, not data absence. Registration is free at dev-console.quran.foundation
(Create an app -> pre-live credentials). The pre-live CONTENT dataset is limited to
al-Fātiḥa and al-Baqarah until production access is approved; the auth flow itself is the
same.

This module implements the client-credentials flow and calls the endpoints, so that the
only step left for the user is registering and putting three values in ``.env``:

    QF_CLIENT_ID, QF_CLIENT_SECRET, QF_ENV=prelive|production

Nothing is fetched until credentials exist: `available()` is False and every call raises
KalimatError-style `QFAuthError`, so a missing token can never be mistaken for "no hadith
on this verse".
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

ALLOWED_HOSTS = {"oauth2.quran.foundation", "prelive-oauth2.quran.foundation",
                 "apis.quran.foundation", "apis-prelive.quran.foundation"}

ENDPOINTS = {
    "production": {"token": "https://oauth2.quran.foundation/oauth2/token",
                   "content": "https://apis.quran.foundation/content/api/v4"},
    "prelive": {"token": "https://prelive-oauth2.quran.foundation/oauth2/token",
                "content": "https://apis-prelive.quran.foundation/content/api/v4"},
}


class QFAuthError(RuntimeError):
    pass


_token: Dict[str, Any] = {"value": None, "expires": 0.0}


def _validate(url: str) -> None:
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.hostname not in ALLOWED_HOSTS:
        raise QFAuthError(f"refusing non-allowlisted URL: {url}")


_ENV_LOADED = False


def _load_dotenv() -> None:
    """Read the repo .env once. Same reason as kalimat: the credentials live in a
    gitignored file, and a client that reads only os.environ reports "not
    configured" while the configuration is on disk."""
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True
    root = Path(__file__).resolve().parents[3]
    for candidate in (root / ".env", root.parent / ".env"):
        if not candidate.is_file():
            continue
        for line in candidate.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


def env() -> str:
    e = (os.environ.get("QF_ENV") or "prelive").strip().lower()
    if e not in ENDPOINTS:
        raise QFAuthError(f"QF_ENV must be 'prelive' or 'production', got {e!r}")
    return e


def available() -> bool:
    _load_dotenv()
    return bool(os.environ.get("QF_CLIENT_ID") and os.environ.get("QF_CLIENT_SECRET"))


def token() -> str:
    """Client-credentials token, cached until it is near expiry."""
    _load_dotenv()
    if not available():
        raise QFAuthError("QF_CLIENT_ID / QF_CLIENT_SECRET are not set — register at "
                          "dev-console.quran.foundation and add them to .env")
    if _token["value"] and time.time() < _token["expires"] - 60:
        return _token["value"]
    url = ENDPOINTS[env()]["token"]
    _validate(url)
    body = urllib.parse.urlencode({
        "client_id": os.environ["QF_CLIENT_ID"],
        "client_secret": os.environ["QF_CLIENT_SECRET"],
        "grant_type": "client_credentials",
        "scope": "content",
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raise QFAuthError(f"token request failed: HTTP {exc.code} "
                          f"{exc.read().decode('utf-8', 'replace')[:200]}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise QFAuthError(f"token transport: {exc}") from exc
    _token["value"] = d.get("access_token")
    _token["expires"] = time.time() + float(d.get("expires_in") or 3600)
    if not _token["value"]:
        raise QFAuthError(f"no access_token in response: {str(d)[:200]}")
    return _token["value"]


def get(path: str, **params: Any) -> Dict[str, Any]:
    """GET a content path with the auth headers; returns parsed JSON."""
    base = ENDPOINTS[env()]["content"]
    url = f"{base}/{path.lstrip('/')}"
    if params:
        url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    _validate(url)
    req = urllib.request.Request(url, headers={
        "x-auth-token": token(), "x-client-id": os.environ["QF_CLIENT_ID"],
        "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        raise QFAuthError(f"HTTP {exc.code} for {path}: "
                          f"{exc.read().decode('utf-8', 'replace')[:200]}") from exc


# ---- the three lenses -----------------------------------------------------
def hadith_references(verse_key: str) -> Dict[str, Any]:
    return get(f"hadith_references/by_ayah/{verse_key}")


def qiraat_junctures(verse_key: str, include: Optional[str] = "readings") -> Dict[str, Any]:
    return get(f"qiraat/junctures/by_verse/{verse_key}", include=include)


def qiraat_matrix(verse_key: str) -> Dict[str, Any]:
    return get(f"qiraat/matrix/by_verse/{verse_key}")


def answers(verse_key: str) -> Dict[str, Any]:
    return get(f"answers/by_ayah/{verse_key}")


def status() -> Dict[str, Any]:
    return {
        "available": available(),
        "env": env() if available() else None,
        "unlocks": ["hadith_references", "qiraat/junctures", "qiraat/matrix", "answers"],
        "register": "https://dev-console.quran.foundation/projects/new",
        "envVars": ["QF_CLIENT_ID", "QF_CLIENT_SECRET", "QF_ENV"],
        "note": ("Without a token these endpoints answer 401 'not a valid JWT', which is "
                 "'not authorised', never 'no data'. Do not read it as absence."),
    }
