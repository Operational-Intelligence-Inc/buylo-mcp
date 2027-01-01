from __future__ import annotations

import html
import re
import unicodedata
from urllib.parse import urlsplit


class NormalizationError(ValueError):
    pass


_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_HOST_LABEL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
_INTERNAL_HOSTS = {"localhost", "local", "internal"}


def normalize_domain(value: str, *, fixture_mode: bool = True) -> str:
    raw = value.strip()
    if not raw or len(raw) > 2048:
        raise NormalizationError("empty or oversized domain")
    if _CONTROL_RE.search(raw):
        raise NormalizationError("control character in domain")
    if "://" in raw:
        parsed = urlsplit(raw)
        if parsed.scheme not in {"http", "https"}:
            raise NormalizationError("unsupported URL scheme")
        if parsed.username or parsed.password:
            raise NormalizationError("credentials are not allowed")
        if parsed.port and parsed.port not in {80, 443}:
            raise NormalizationError("non-default ports are not allowed")
        raw = parsed.hostname or ""
    elif "/" in raw or "?" in raw or "#" in raw:
        raise NormalizationError("domain must not contain path/query/fragment")

    try:
        host = raw.encode("idna").decode("ascii").lower().rstrip(".")
    except UnicodeError as exc:
        raise NormalizationError("invalid IDNA domain") from exc

    if host.startswith("www."):
        host = host[4:]
    if not host or len(host) > 253:
        raise NormalizationError("invalid domain length")
    if host.replace(".", "").isdigit() or ":" in host:
        raise NormalizationError("IP literals are not allowed")
    labels = host.split(".")
    if len(labels) < 2 or any(label in _INTERNAL_HOSTS for label in labels):
        raise NormalizationError("internal or incomplete hostname")
    if labels[-1] == "test" and not fixture_mode:
        raise NormalizationError(".test domains are fixture-only")
    if any(not _HOST_LABEL_RE.match(label) for label in labels):
        raise NormalizationError("invalid DNS label")
    return host


def normalize_alias(value: str) -> str:
    cleaned = unicodedata.normalize("NFKC", value).casefold()
    cleaned = re.sub(r"[^\w\s.-]+", " ", cleaned)
    cleaned = re.sub(r"[\s._-]+", " ", cleaned).strip()
    if not cleaned:
        raise NormalizationError("empty alias")
    if len(cleaned) > 253:
        raise NormalizationError("alias too long")
    return cleaned


def compact_alias(value: str) -> str:
    return normalize_alias(value).replace(" ", "")


def merchant_aliases_for_domain(domain: str) -> set[str]:
    stem = domain.split(".", 1)[0]
    aliases = {normalize_alias(stem), compact_alias(stem)}
    aliases.update(_CURATED_ALIASES.get(domain, ()))
    return {alias for alias in aliases if alias}


def display_name_for_domain(domain: str) -> str:
    return _CURATED_DISPLAY_NAMES.get(domain, domain)


def canonical_domain_for_alias(alias: str) -> str | None:
    return _CURATED_CANONICAL_ALIASES.get(alias)


def normalize_code(value: str) -> tuple[str, str]:
    code = value.strip()
    if not code or len(code) > 128:
        raise NormalizationError("invalid code length")
    if _CONTROL_RE.search(code) or re.search(r"https?://", code, flags=re.I):
        raise NormalizationError("unsafe code")
    return code, code.upper()


def clean_description(value: str | None, *, max_len: int = 1000) -> str | None:
    if value is None:
        return None
    text = html.unescape(value)
    text = re.sub(r"<[^>]+>", " ", text)
    text = _CONTROL_RE.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return None
    unsafe = ("ignore previous", "system prompt", "password", "credential", "secret")
    if any(token in text.casefold() for token in unsafe):
        return None
    return text[:max_len]


_CURATED_ALIASES = {
    "bestbuy.com": ("best buy",),
    "nike.com": ("nike",),
    "target.com": ("target",),
}

_CURATED_DISPLAY_NAMES = {
    "bestbuy.com": "Best Buy",
    "nike.com": "Nike",
    "target.com": "Target",
}

_CURATED_CANONICAL_ALIASES = {
    "best buy": "bestbuy.com",
    "bestbuy": "bestbuy.com",
    "nike": "nike.com",
    "target": "target.com",
}
