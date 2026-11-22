from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class BookmarksPage(BasePage):
    PATH = "/bookmarks"

    BOOKMARK_LIST = (By.CSS_SELECTOR, "ul.bookmark-list")
    TITLE_SPANS = (By.CSS_SELECTOR, "ul.bookmark-list li .title a span")
    EMPTY_MESSAGE = (By.XPATH, "//*[contains(text(), 'You have no bookmarks yet')]")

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
        return [e.text for e in self.driver.find_elements(*self.TITLE_SPANS)]

    def tags_of(self, title):
        xpath = self._item_xpath(title) + "//*[contains(@class,'tags')]//a"
        return [e.text for e in self.driver.find_elements(By.XPATH, xpath)]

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