from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import BASE_URL, TIMEOUT


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, TIMEOUT)

    def open(self, path=""):
        self.driver.get(f"{BASE_URL}{path}")

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type_text(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def text_of(self, locator):
        return self.find(locator).text

    def is_visible(self, locator):
        try:
            self.find(locator)
            return True
        except TimeoutException:
            return False

    def wait_for_url_contains(self, fragment):
        return self.wait.until(EC.url_contains(fragment))

    @property
    def current_url(self):
        return self.driver.current_url

    def is_on(self, path_or_fragment):
        return path_or_fragment in self.driver.current_url

    def wait_for_url_not_contains(self, fragment):
        return self.wait.until(lambda d: fragment not in d.current_url)