"""Strict parsing for the API's CORS origin allowlist."""
import os
from urllib.parse import urlsplit


DEFAULT_CORS_ORIGINS = (
    "http://localhost:3000",
    "http://localhost:5173",
)


def parse_cors_origins(value=None):
    """Return validated HTTP(S) origins from a comma-separated setting.

    An unset or whitespace-only setting is safe for local development only.
    Wildcards, credentials, paths, query strings, fragments and invalid ports
    are rejected so an accidental broad policy cannot reach production.
    """
    if value is None:
        value = os.getenv("CORS_ORIGINS", "")

    if not value or not value.strip():
        return list(DEFAULT_CORS_ORIGINS)

    origins = []
    seen = set()
    for raw_origin in value.split(","):
        candidate = raw_origin.strip()
        if not candidate:
            raise ValueError("CORS_ORIGINS contains an empty origin")
        if candidate == "*":
            raise ValueError("Wildcard CORS origins are not allowed")

        try:
            parsed = urlsplit(candidate)
            # Accessing .port performs validation and raises for malformed ports.
            port = parsed.port
        except ValueError as exc:
            raise ValueError(f"Invalid CORS origin: {candidate!r}") from exc

        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError(f"CORS origin must be an absolute HTTP(S) origin: {candidate!r}")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("CORS origins must not contain credentials")
        if parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
            raise ValueError(f"CORS origin must not contain a path, query or fragment: {candidate!r}")

        host = parsed.hostname.lower()
        if ":" in host:  # IPv6 literal
            host = f"[{host}]"
        normalized = f"{parsed.scheme.lower()}://{host}"
        if port is not None:
            normalized = f"{normalized}:{port}"

        if normalized not in seen:
            origins.append(normalized)
            seen.add(normalized)

    if not origins:
        raise ValueError("CORS_ORIGINS must contain at least one origin")
    return origins
