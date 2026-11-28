import os
import uuid

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config import BROWSER, DEFAULT_TEST_URL, HEADLESS, LD_PASSWORD, LD_USERNAME
from pages.bookmark_form_page import BookmarkFormPage
from pages.bookmarks_page import BookmarksPage
from pages.login_page import LoginPage


def _make_driver():
    if BROWSER == "firefox":
        options = FirefoxOptions()
        if HEADLESS:
            options.add_argument("-headless")
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")
        return webdriver.Firefox(options=options)

    # Default to Chrome
    options = ChromeOptions()
    if HEADLESS:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


@pytest.fixture
def driver():
    drv = _make_driver()
    yield drv
    drv.quit()


@pytest.fixture
def login_page(driver):
    return LoginPage(driver).load()


@pytest.fixture
def logged_in_driver(driver):
    login = LoginPage(driver).load()
    login.login(LD_USERNAME, LD_PASSWORD)
    login.wait_for_url_contains("/bookmarks")
    return driver


@pytest.fixture
def bookmark_form(logged_in_driver):
    return BookmarkFormPage(logged_in_driver).load()


@pytest.fixture
def bookmarks_page(logged_in_driver):
    return BookmarksPage(logged_in_driver).load()


@pytest.fixture
def unique_title():
    return f"selenium-{uuid.uuid4().hex[:8]}"


@pytest.fixture
def create_bookmark(logged_in_driver):
    """
    Factory fixture: creates bookmarks through the UI and deletes every one of them
    on teardown. Returns a record dict; if a test renames the bookmark it must
    update record["title"] so teardown can find it.
    """
    created = []

    def _create(title, tags="", url=None):
        record = {"title": title, "url": url or f"{DEFAULT_TEST_URL}/{title}"}
        created.append(record)  # tracked before the UI call so a half-failed create is still cleaned up
        BookmarkFormPage(logged_in_driver).load().add_bookmark(
            record["url"], title=title, tags=tags
        )
        return record

    yield _create

    bookmarks = BookmarksPage(logged_in_driver)
    for record in created:
        try:
            bookmarks.load()
            if record["title"] in bookmarks.titles():
                bookmarks.remove_bookmark(record["title"])
        except WebDriverException:
            # Cleanup is best-effort; a failure here must not mask the real test result.
            pass


@pytest.fixture
def created_bookmark(create_bookmark, logged_in_driver, unique_title):
    """A single bookmark that already exists and is visible in the list."""
    record = create_bookmark(unique_title)
    BookmarksPage(logged_in_driver).load().wait_for_bookmark(unique_title)
    return record


@pytest.fixture
def paired_bookmarks(create_bookmark, logged_in_driver):
    """
    Factory returning a BookmarksPage after creating two bookmarks: a target
    (optionally tagged) and an untagged 'other' one, used by search/filter tests.
    """

    def _create(target_title, other_title, tag=""):
        create_bookmark(target_title, tags=tag)
        create_bookmark(other_title)
        bookmarks = BookmarksPage(logged_in_driver).load()
        bookmarks.wait_for_bookmark(target_title)
        bookmarks.wait_for_bookmark(other_title)
        return bookmarks

    return _create


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when in ("setup", "call") and report.failed and "driver" in item.funcargs:
        os.makedirs("screenshots", exist_ok=True)
        item.funcargs["driver"].save_screenshot(f"screenshots/{item.name}.png")