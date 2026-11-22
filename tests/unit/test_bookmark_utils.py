import datetime
import pytest
import os
import sys

# Ensure linkding is on python path so we can import helpers directly
# In local dev: ../../../linkding
# In GitHub Actions CI: ./linkding (nested inside the workspace root)
current_dir = os.path.dirname(__file__)
candidate_paths = [
    os.path.abspath(os.path.join(current_dir, "..", "..", "..", "linkding")),
    os.path.abspath(os.path.join(current_dir, "..", "..", "linkding")),
    os.path.abspath("linkding"),
]
for p in candidate_paths:
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

from bookmarks.utils import (
    normalize_url,
    get_safe_return_url,
    parse_timestamp,
    unique,
)


# ==============================================================================
# Tests for bookmarks.utils.normalize_url
# ==============================================================================

@pytest.mark.unit
@pytest.mark.parametrize(
    "input_url, expected",
    [
        ("https://Example.COM/Path/To/Page/", "https://example.com/Path/To/Page"),
        ("HTTP://EXAMPLE.COM", "http://example.com"),
        ("https://example.com:8080/test/", "https://example.com:8080/test"),
        ("https://example.com?b=2&a=1&c=3", "https://example.com?a=1&b=2&c=3"),
        ("https://example.com/page/#section", "https://example.com/page#section"),
    ],
)
def test_normalize_url_positive(input_url, expected):
    """Test standard valid URL normalization."""
    assert normalize_url(input_url) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "invalid_input",
    [
        None,
        12345,
        "",
        "   ",
        "\t\n",
    ],
)
def test_normalize_url_negative_and_empty(invalid_input):
    """Negative cases: empty or non-string inputs should return empty string."""
    assert normalize_url(invalid_input) == ""


@pytest.mark.unit
def test_normalize_url_boundary_cases():
    """Boundary cases: very long URLs, special characters, and Unicode characters."""
    long_path = "a" * 1000
    long_url = f"https://example.com/{long_path}/"
    assert normalize_url(long_url) == f"https://example.com/{long_path}"

    special_url = "https://example.com/search?q=%20%26%24%23"
    assert normalize_url(special_url) == special_url


# ==============================================================================
# Tests for bookmarks.utils.get_safe_return_url
# ==============================================================================

@pytest.mark.unit
@pytest.mark.parametrize(
    "return_url, fallback, expected",
    [
        ("/bookmarks", "/default", "/bookmarks"),
        ("/settings/general", "/default", "/settings/general"),
        ("/tags", "/fallback", "/tags"),
    ],
)
def test_get_safe_return_url_positive(return_url, fallback, expected):
    """Positive cases: valid internal relative paths are preserved."""
    assert get_safe_return_url(return_url, fallback) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "untrusted_url",
    [
        "https://malicious.com",
        "http://evil.com/login",
        "//external.com",
        "javascript:alert(1)",
    ],
)
def test_get_safe_return_url_negative_open_redirect(untrusted_url):
    """Negative cases: external domains or dangerous schemes are rejected."""
    fallback = "/bookmarks"
    assert get_safe_return_url(untrusted_url, fallback) == fallback


@pytest.mark.unit
@pytest.mark.parametrize(
    "empty_or_boundary_url",
    [
        "",
        None,
        "/",
        "/1234",  # starts with digits instead of letters
        "   ",
    ],
)
def test_get_safe_return_url_boundary_cases(empty_or_boundary_url):
    """Boundary cases: empty values or invalid regex paths fall back safely."""
    fallback = "/safe-fallback"
    assert get_safe_return_url(empty_or_boundary_url, fallback) == fallback


# ==============================================================================
# Tests for bookmarks.utils.parse_timestamp
# ==============================================================================

@pytest.mark.unit
def test_parse_timestamp_positive():
    """Positive cases: parse standard unix timestamps."""
    result = parse_timestamp("1609459200")
    assert isinstance(result, datetime.datetime)
    assert result.year == 2021


@pytest.mark.unit
@pytest.mark.parametrize(
    "invalid_timestamp",
    [
        "not-a-number",
        "abc",
        "",
        "12.34.56",
    ],
)
def test_parse_timestamp_negative(invalid_timestamp):
    """Negative cases: non-integer strings raise ValueError."""
    with pytest.raises(ValueError, match="is not a valid timestamp"):
        parse_timestamp(invalid_timestamp)


@pytest.mark.unit
def test_parse_timestamp_boundary_out_of_range():
    """Boundary case: exceptionally huge timestamp that exceeds supported limits."""
    with pytest.raises(ValueError, match="exceeds maximum value"):
        parse_timestamp("99999999999999999999999999999999")


# ==============================================================================
# Tests for bookmarks.utils.unique
# ==============================================================================

@pytest.mark.unit
def test_unique_positive_and_boundary():
    """Test deduplication with key extractor."""
    items = ["python", "Python", "PYTHON", "django", "DJANGO"]
    deduped = unique(items, key=str.lower)
    assert len(deduped) == 2
    assert {x.lower() for x in deduped} == {"python", "django"}

    assert unique([], key=str.lower) == []
