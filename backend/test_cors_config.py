import pytest

from cors_config import DEFAULT_CORS_ORIGINS, parse_cors_origins


def test_unset_and_blank_values_use_local_development_origins(monkeypatch):
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    assert parse_cors_origins() == list(DEFAULT_CORS_ORIGINS)
    assert parse_cors_origins("   ") == list(DEFAULT_CORS_ORIGINS)


def test_parses_and_deduplicates_exact_origins():
    assert parse_cors_origins(
        "https://app.example.com, https://admin.example.com, https://app.example.com/"
    ) == ["https://app.example.com", "https://admin.example.com"]


@pytest.mark.parametrize(
    "value",
    [
        "*",
        "https://example.com/path",
        "https://example.com?x=1",
        "https://user:pass@example.com",
        "ftp://example.com",
        "example.com",
        "https://example.com:invalid",
        "https://example.com,",
        ",https://example.com",
    ],
)
def test_rejects_unsafe_or_malformed_origins(value):
    with pytest.raises(ValueError):
        parse_cors_origins(value)


def test_supports_ipv6_and_explicit_ports():
    assert parse_cors_origins("http://[::1]:8000") == ["http://[::1]:8000"]
