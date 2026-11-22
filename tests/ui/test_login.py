import pytest

from config import LD_PASSWORD, LD_USERNAME


@pytest.mark.ui
def test_valid_login_redirects_to_bookmarks(login_page):
    login_page.login(LD_USERNAME, LD_PASSWORD)
    login_page.wait_for_url_contains("/bookmarks")
    assert "/bookmarks" in login_page.driver.current_url


@pytest.mark.ui
def test_invalid_password_shows_error(login_page):
    login_page.login(LD_USERNAME, "wrong-password")
    assert "/login" in login_page.driver.current_url
    assert login_page.error_text() != ""


@pytest.mark.ui
def test_empty_credentials_stay_on_login_page(login_page):
    login_page.login("", "")
    assert "/login" in login_page.driver.current_url