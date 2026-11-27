import pytest

from pages.bookmark_form_page import BookmarkFormPage


@pytest.mark.ui
def test_new_bookmark_form_is_displayed(bookmark_form):
    assert bookmark_form.heading_text() == "New bookmark"


@pytest.mark.ui
def test_empty_url_shows_error(bookmark_form):
    bookmark_form.save()
    assert bookmark_form.is_on("/bookmarks/new")
    assert bookmark_form.error_text() != ""


@pytest.mark.ui
def test_invalid_url_shows_validation_error(bookmark_form):
    bookmark_form.fill(url="not-a-valid-url-format")
    bookmark_form.save()
    assert bookmark_form.is_on("/bookmarks/new")
    assert bookmark_form.error_text() != ""
