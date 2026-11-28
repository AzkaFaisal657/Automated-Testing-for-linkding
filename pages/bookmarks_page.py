from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class BookmarksPage(BasePage):
    PATH = "/bookmarks"

    TITLE_SPANS = (By.CSS_SELECTOR, "ul.bookmark-list li .title a span")
    EMPTY_CONTAINER = (By.CSS_SELECTOR, "div.empty")
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[name='q']")
    LOGOUT_BUTTON = (By.CSS_SELECTOR, "form[action*='logout'] button")

    def load(self):
        self.open(self.PATH)
        return self

    @staticmethod
    def _xpath_literal(value):
        """Return value as a valid XPath 1.0 string literal (XPath has no backslash escapes)."""
        if "'" not in value:
            return f"'{value}'"
        if '"' not in value:
            return f'"{value}"'
        parts = value.split("'")
        return "concat(" + ", \"'\", ".join(f"'{p}'" for p in parts) + ")"

    @staticmethod
    def _item_xpath(title):
        literal = BookmarksPage._xpath_literal(title)
        return (
            "//ul[contains(@class,'bookmark-list')]/li"
            f"[.//div[contains(@class,'title')]//span[normalize-space()={literal}]]"
        )

    def item(self, title):
        return (By.XPATH, self._item_xpath(title))

    def wait_for_bookmark(self, title):
        return self.find(self.item(title))

    def wait_until_gone(self, title):
        return self.wait.until(EC.invisibility_of_element_located(self.item(title)))

    def titles(self):
        # No WebDriverWait here: wait.until() treats an empty list as "not ready"
        # and would time out on an empty bookmark list.
        for _ in range(3):
            try:
                return [e.text for e in self.driver.find_elements(*self.TITLE_SPANS)]
            except StaleElementReferenceException:
                continue
        return []

    def tags_of(self, title):
        xpath = self._item_xpath(title) + "//*[contains(@class,'tags')]//a"

        def _get_tags(driver):
            try:
                elements = driver.find_elements(By.XPATH, xpath)
                tag_texts = [e.text.strip() for e in elements if e.text.strip()]
                return tag_texts if tag_texts else False
            except StaleElementReferenceException:
                return False

        try:
            return self.wait.until(_get_tags)
        except TimeoutException:
            return []

    def click_edit(self, title):
        self.click((By.XPATH, self._item_xpath(title) + "//a[normalize-space()='Edit']"))

    def click_remove(self, title):
        self.click((By.XPATH, self._item_xpath(title) + "//button[normalize-space()='Remove']"))

    def confirm_remove(self):
        self.click(
            (
                By.XPATH,
                "//*[self::button or self::a][contains(normalize-space(.), 'Confirm')]",
            )
        )

    def remove_bookmark(self, title):
        self.click_remove(title)
        self.confirm_remove()
        self.wait_until_gone(title)

    def search(self, query):
        search_field = self.find(self.SEARCH_INPUT)
        search_field.clear()
        search_field.send_keys(query)
        search_field.send_keys(Keys.RETURN)
        # Block until the results page is loaded, so later steps never read the pre-search DOM.
        self.wait.until(lambda d: "q=" in d.current_url)

    def filter_by_tag(self, tag_name):
        literal = self._xpath_literal(tag_name)
        self.click(
            (
                By.XPATH,
                f"//div[contains(@class,'tag-cloud')]//a[@data-is-tag-item][normalize-space()={literal}]",
            )
        )

    def is_empty_state_displayed(self):
        def _empty_visible(driver):
            try:
                return driver.find_element(*self.EMPTY_CONTAINER).is_displayed()
            except (NoSuchElementException, StaleElementReferenceException):
                return False

        try:
            return self.wait.until(_empty_visible)
        except TimeoutException:
            return False

    def empty_state_text(self):
        # Find and read the text in one retried step: the element can go stale between
        # find() and .text if the page is still reloading.
        def _text(driver):
            try:
                return driver.find_element(*self.EMPTY_CONTAINER).text or False
            except (NoSuchElementException, StaleElementReferenceException):
                return False

        try:
            return self.wait.until(_text)
        except TimeoutException:
            return ""

    def logout(self):
        self.click(self.LOGOUT_BUTTON)