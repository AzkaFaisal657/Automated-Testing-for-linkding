from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class BookmarksPage(BasePage):
    PATH = "/bookmarks"

    BOOKMARK_LIST = (By.CSS_SELECTOR, "ul.bookmark-list")
    TITLE_SPANS = (By.CSS_SELECTOR, "ul.bookmark-list li .title a span")
    EMPTY_MESSAGE = (By.XPATH, "//*[contains(text(), 'You have no bookmarks yet')]")
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[name='q']")
    EMPTY_CONTAINER = (By.CSS_SELECTOR, "div.empty")
    TAG_CLOUD = (By.CSS_SELECTOR, ".tag-cloud")

    def load(self):
        self.open(self.PATH)
        return self

    @staticmethod
    def _item_xpath(title):
        return (
            "//ul[contains(@class,'bookmark-list')]/li"
            f"[.//div[contains(@class,'title')]//span[normalize-space()='{title}']]"
        )

    def item(self, title):
        return (By.XPATH, self._item_xpath(title))

    def wait_for_bookmark(self, title):
        return self.find(self.item(title))

    def wait_until_gone(self, title):
        return self.wait.until(EC.invisibility_of_element_located(self.item(title)))

    def titles(self):
        import time
        from selenium.common.exceptions import StaleElementReferenceException
        end_time = time.time() + 10
        while time.time() < end_time:
            try:
                elements = self.driver.find_elements(*self.TITLE_SPANS)
                return [e.text for e in elements]
            except StaleElementReferenceException:
                time.sleep(0.5)
        return []

    def tags_of(self, title):
        import time
        end_time = time.time() + 5
        xpath = self._item_xpath(title) + "//*[contains(@class,'tags')]//a"
        while time.time() < end_time:
            elements = self.driver.find_elements(By.XPATH, xpath)
            tags = [e.text.strip() for e in elements if e.text.strip()]
            if tags:
                return tags
            time.sleep(0.3)
        return []

    def click_edit(self, title):
        self.click((By.XPATH, self._item_xpath(title) + "//a[normalize-space()='Edit']"))

    def click_remove(self, title):
        self.click((By.XPATH, self._item_xpath(title) + "//button[normalize-space()='Remove']"))

    def confirm_remove(self):
        self.click(
            (
                By.XPATH,
                "//*[self::button or self::a]"
                "[contains(normalize-space(.), 'Confirm')]",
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

    def filter_by_tag(self, tag_name):
        tag_selector = (
            By.XPATH,
            f"//div[contains(@class,'tag-cloud')]//a[@data-is-tag-item][normalize-space()='{tag_name}']",
        )
        self.click(tag_selector)

    def is_empty_state_displayed(self):
        try:
            return self.find(self.EMPTY_CONTAINER).is_displayed()
        except Exception:
            return False

    def empty_state_text(self):
        return self.text_of(self.EMPTY_CONTAINER)
