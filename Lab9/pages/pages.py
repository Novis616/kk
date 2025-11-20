from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urlparse

from config.test_data import BASE_URL


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def open(self, path: str = ""):
        url = BASE_URL.rstrip("/") + "/" + path.lstrip("/")
        self.driver.get(url)

    def click(self, by, locator):
        element = self.wait.until(EC.element_to_be_clickable((by, locator)))
        element.click()
        return element

    def type(self, by, locator, text: str):
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        element.clear()
        element.send_keys(text)
        return element

    def get_text(self, by, locator):
        element = self.wait.until(EC.visibility_of_element_located((by, locator)))
        return element.text

    def element_contains_text(self, by, locator, expected_substring: str) -> bool:
        text = self.get_text(by, locator)
        return expected_substring in text

    def wait_url_contains(self, fragment: str):
        self.wait.until(EC.url_contains(fragment))

    def current_url(self) -> str:
        return self.driver.current_url


class LoginPage(BasePage):
    EMAIL_INPUT = (By.CSS_SELECTOR, "input#email")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input#password")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

    def open_login(self):
        self.open("/login")

    def login(self, email: str, password: str):
        self.type(*self.EMAIL_INPUT, text=email)
        self.type(*self.PASSWORD_INPUT, text=password)
        self.click(*self.SUBMIT_BUTTON)


class RegisterPage(BasePage):
    EMAIL_INPUT = (By.CSS_SELECTOR, "input#email")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input#password")
    HONEYPOT_INPUT = (By.CSS_SELECTOR, "input[name='birthday']")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")

    def open_register(self):
        self.open("/register")

    def register(self, email: str, password: str):
        self.type(*self.EMAIL_INPUT, text=email)
        self.type(*self.PASSWORD_INPUT, text=password)
        element = self.wait.until(EC.presence_of_element_located(self.HONEYPOT_INPUT))
        assert element.get_attribute("value") in ("", None)
        self.click(*self.SUBMIT_BUTTON)


class MainPage(BasePage):
    CATEGORY_LINKS = (By.CSS_SELECTOR, "div.cat_subdom > a")
    TOPIC_LINK = (By.CSS_SELECTOR, "a div.question-theme")

    def open_main(self):
        self.open("/")

    def open_category_by_text(self, text: str):
        links = self.wait.until(EC.presence_of_all_elements_located(self.CATEGORY_LINKS))
        for link in links:
            if text.strip().lower() in link.text.strip().lower():
                link.click()
                return
        raise AssertionError(f"Category link with text '{text}' not found")

    def open_first_topic(self):
        topics = self.wait.until(EC.presence_of_all_elements_located(self.TOPIC_LINK))
        base_domain = urlparse(BASE_URL).netloc

        for topic in topics:
            # get the enclosing <a> for the topic card
            anchor = topic.find_element(By.XPATH, "./ancestor::a[1]")
            href = anchor.get_attribute("href") or ""
            href_domain = urlparse(href).netloc

            # click only internal links (same domain or relative URLs)
            if not href_domain or href_domain == base_domain:
                anchor.click()
                return

        raise AssertionError("No internal forum topic link found on the main page")

    def open_topic_by_url_part(self, url_part: str):
        topics = self.wait.until(EC.presence_of_all_elements_located(self.TOPIC_LINK))
        base_domain = urlparse(BASE_URL).netloc

        for topic in topics:
            # get the enclosing &<a> for the topic card
            anchor = topic.find_element(By.XPATH, "./ancestor::a[1]")
            href = anchor.get_attribute("href") or ""
            href_domain = urlparse(href).netloc

            # only consider internal links (same domain or relative URLs)
            if (not href_domain or href_domain == base_domain) and url_part in href:
                # use JS click in case the element is overlapped or otherwise not directly interactable
                self.driver.execute_script("arguments[0].click();", anchor)
                return

        raise AssertionError(f"No internal forum topic link found matching '{url_part}' on the main page")


class CategoryPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "h1.model")
    BREADCRUMB = (By.CSS_SELECTOR, "div.breadcrumb")

    def get_title_text(self) -> str:
        return self.get_text(*self.TITLE)

    def get_breadcrumb_text(self) -> str:
        return self.get_text(*self.BREADCRUMB)


class TopicPage(BasePage):
    def url_contains(self, fragment: str) -> bool:
        self.wait_url_contains(fragment)
        return fragment in self.current_url()