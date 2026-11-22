import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from config import HEADLESS, LD_PASSWORD, LD_USERNAME
from pages.login_page import LoginPage


@pytest.fixture
def driver():
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


@pytest.fixture
def login_page(driver):
    return LoginPage(driver).load()


@pytest.fixture
def logged_in_driver(driver):
    LoginPage(driver).load().login(LD_USERNAME, LD_PASSWORD)
    return driver


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and "driver" in item.funcargs:
        os.makedirs("screenshots", exist_ok=True)
        item.funcargs["driver"].save_screenshot(f"screenshots/{item.name}.png")