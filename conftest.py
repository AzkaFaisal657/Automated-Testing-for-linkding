import os
import uuid

import pytest
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config import BROWSER, HEADLESS, LD_PASSWORD, LD_USERNAME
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
def test_bookmark(logged_in_driver, unique_title):
    """
    Creates a bookmark via UI before the test and ensures it is deleted
    during teardown so tests remain isolated and independent.
    """
    url = f"https://example.com/{unique_title}"
    form = BookmarkFormPage(logged_in_driver).load()
    form.add_bookmark(url, title=unique_title)

    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(unique_title)

    yield {"title": unique_title, "url": url}

    # Teardown: cleanly delete bookmark if it still exists
    try:
        bookmarks.load()
        if unique_title in bookmarks.titles():
            bookmarks.remove_bookmark(unique_title)
    except (TimeoutException, NoSuchElementException):
        pass


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when in ("setup", "call") and report.failed and "driver" in item.funcargs:
        os.makedirs("screenshots", exist_ok=True)
        item.funcargs["driver"].save_screenshot(f"screenshots/{item.name}.png")
