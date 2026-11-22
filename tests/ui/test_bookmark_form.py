import pytest


@pytest.mark.ui
def test_new_bookmark_form_is_displayed(bookmark_form):
    assert bookmark_form.heading_text() == "New bookmark"


@pytest.mark.ui
def test_empty_url_shows_error(bookmark_form):
    bookmark_form.save()
    assert "/bookmarks/new" in bookmark_form.driver.current_url
    assert bookmark_form.error_text() != ""