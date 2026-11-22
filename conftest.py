import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config import HEADLESS, LD_PASSWORD, LD_USERNAME
from pages.bookmark_form_page import BookmarkFormPage
from pages.bookmarks_page import BookmarksPage
from pages.login_page import LoginPage


@pytest.fixture
def driver():
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    drv = webdriver.Chrome(options=options)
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


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when in ("setup", "call") and report.failed and "driver" in item.funcargs:
        os.makedirs("screenshots", exist_ok=True)
        item.funcargs["driver"].save_screenshot(f"screenshots/{item.name}.png")