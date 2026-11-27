import pytest

from config import LD_PASSWORD, LD_USERNAME
from pages.bookmarks_page import BookmarksPage


@pytest.mark.ui
def test_valid_login_redirects_to_bookmarks(login_page):
    login_page.login(LD_USERNAME, LD_PASSWORD)
    login_page.wait_for_url_contains("/bookmarks")
    assert login_page.is_on("/bookmarks")


@pytest.mark.ui
def test_invalid_password_shows_error(login_page):
    login_page.login(LD_USERNAME, "wrong-password")
    assert login_page.is_on("/login")
    assert login_page.error_text() != ""


@pytest.mark.ui
def test_empty_credentials_stay_on_login_page(login_page):
    login_page.login("", "")
    assert login_page.is_on("/login")


@pytest.mark.ui
def test_logout_redirects_to_login(logged_in_driver):
    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.logout()
    bookmarks.wait_for_url_contains("/login")
    assert bookmarks.is_on("/login")
