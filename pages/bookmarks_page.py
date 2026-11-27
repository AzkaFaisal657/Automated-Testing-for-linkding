from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class BookmarksPage(BasePage):
    PATH = "/bookmarks"

    BOOKMARK_LIST = (By.CSS_SELECTOR, "ul.bookmark-list")
    TITLE_SPANS = (By.CSS_SELECTOR, "ul.bookmark-list li .title a span")
    EMPTY_CONTAINER = (By.CSS_SELECTOR, "div.empty")
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[name='q']")
    PROFILE_DROPDOWN_BUTTON = (By.CSS_SELECTOR, "header .dropdown-toggle")
    LOGOUT_LINK = (By.XPATH, "//header//a[normalize-space()='Log out' or contains(@href, 'logout')]")

    def load(self):
        self.open(self.PATH)
        return self

    @staticmethod
    def _item_xpath(title):
        # Escapes single quotes safely if present in title
        safe_title = title.replace("'", "\\'")
        return (
            "//ul[contains(@class,'bookmark-list')]/li"
            f"[.//div[contains(@class,'title')]//span[normalize-space()='{safe_title}']]"
        )

    def item(self, title):
        return (By.XPATH, self._item_xpath(title))

    def wait_for_bookmark(self, title):
        return self.find(self.item(title))

    def wait_until_gone(self, title):
        return self.wait.until(EC.invisibility_of_element_located(self.item(title)))

    def titles(self):
        def _get_titles(driver):
            try:
                elements = driver.find_elements(*self.TITLE_SPANS)
                return [e.text for e in elements]
            except StaleElementReferenceException:
                return False

        result = self.wait.until(_get_titles)
        return result if result is not False else []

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

    def filter_by_tag(self, tag_name):
        tag_selector = (
            By.XPATH,
            f"//div[contains(@class,'tag-cloud')]//a[@data-is-tag-item][normalize-space()='{tag_name}']",
        )
        self.click(tag_selector)

    def is_empty_state_displayed(self):
        try:
            return self.find(self.EMPTY_CONTAINER).is_displayed()
        except (TimeoutException, NoSuchElementException):
            return False

    def empty_state_text(self):
        return self.text_of(self.EMPTY_CONTAINER)

    def logout(self):
        # Direct navigation to logout url or via header link
        self.open("/logout/")
