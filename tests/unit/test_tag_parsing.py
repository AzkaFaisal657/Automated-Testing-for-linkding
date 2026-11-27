import os
import sys
import pytest

# Ensure linkding candidate paths are accessible
current_dir = os.path.dirname(__file__)
candidate_paths = [
    os.path.abspath(os.path.join(current_dir, "..", "..", "..", "linkding")),
    os.path.abspath(os.path.join(current_dir, "..", "..", "linkding")),
    os.path.abspath("linkding"),
]
for p in candidate_paths:
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "bookmarks",
        ],
        LD_DISABLE_URL_VALIDATION=False,
    )
    django.setup()

from bookmarks.models import parse_tag_string, build_tag_string


# ==============================================================================
# Unit tests for bookmarks.models.parse_tag_string
# ==============================================================================

@pytest.mark.unit
@pytest.mark.parametrize(
    "tag_string, expected",
    [
        ("python, django, selenium", ["django", "python", "selenium"]),
        ("code, testing", ["code", "testing"]),
        ("single", ["single"]),
        ("  spaces  ,  trimmed  ", ["spaces", "trimmed"]),
    ],
)
def test_parse_tag_string_positive(tag_string, expected):
    """Positive cases: valid comma-delimited strings parsed and sorted."""
    assert parse_tag_string(tag_string) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "empty_or_invalid",
    [
        "",
        "   ",
        None,
        ",,,,",
    ],
)
def test_parse_tag_string_empty_and_negative(empty_or_invalid):
    """Negative and empty cases: gracefully returns an empty list."""
    assert parse_tag_string(empty_or_invalid) == []


@pytest.mark.unit
def test_parse_tag_string_deduplication():
    """Boundary case: deduplicates tags case-insensitively and returns sorted output."""
    raw = "python, Python, PYTHON, django, Django"
    result = parse_tag_string(raw)
    assert len(result) == 2
    assert [x.lower() for x in result] == ["django", "python"]


@pytest.mark.unit
def test_parse_tag_string_custom_delimiter():
    """Boundary case: parses strings using custom delimiters like space or semicolons."""
    result = parse_tag_string("web;api;frontend", delimiter=";")
    assert result == ["api", "frontend", "web"]


# ==============================================================================
# Unit tests for bookmarks.models.build_tag_string
# ==============================================================================

@pytest.mark.unit
def test_build_tag_string_positive():
    """Positive case: joins list of tag names with default delimiter."""
    tags = ["django", "python", "selenium"]
    assert build_tag_string(tags) == "django,python,selenium"


@pytest.mark.unit
def test_build_tag_string_custom_delimiter():
    """Boundary case: joins tags with space delimiter."""
    tags = ["django", "python"]
    assert build_tag_string(tags, delimiter=" ") == "django python"


@pytest.mark.unit
def test_build_tag_string_empty():
    """Boundary case: empty list produces empty string."""
    assert build_tag_string([]) == ""
