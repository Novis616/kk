import pytest
import uuid

from config.test_data import (
    LOGIN_DATA,
    REGISTER_DATA,
    CATEGORY_DATA,
    TOPIC_DATA,
    BASE_URL,
)
from pages.pages import LoginPage, RegisterPage, MainPage, CategoryPage, TopicPage


def test_login_success(driver, browser_name):
    data = LOGIN_DATA["valid"]
    login_page = LoginPage(driver)

    login_page.open_login()
    login_page.login(email=data["email"], password=data["password"])

    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    wait = WebDriverWait(driver, 15)
    user_element = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".login-icon button div"))
    )
    assert data["expected_username_fragment"] in user_element.text


def test_registration_success_redirects_to_main(driver, browser_name):
    data = REGISTER_DATA["valid"]
    register_page = RegisterPage(driver)

    domain = data["email"].split("@", 1)[1]
    unique_email = f"auto_{uuid.uuid4().hex}@{domain}"

    register_page.open_register()
    register_page.register(email=unique_email, password=data["password"])

    register_page.wait_url_contains(BASE_URL.rstrip("/"))
    assert register_page.current_url().rstrip("/") == BASE_URL.rstrip("/")


def test_enter_category_from_main(driver, browser_name):
    data = CATEGORY_DATA["from_main_to_category"]
    main_page = MainPage(driver)
    category_page = CategoryPage(driver)

    main_page.open_main()
    main_page.open_category_by_text(data["category_link_text"])

    title_text = category_page.get_title_text()
    assert data["expected_h1_text"].lower() in title_text.lower()


def test_enter_topic_from_main(driver, browser_name):
    data = TOPIC_DATA["from_main_to_topic"]
    main_page = MainPage(driver)
    topic_page = TopicPage(driver)

    main_page.open_main()
    main_page.open_topic_by_url_part(data["expected_url_part"])

    assert topic_page.url_contains(data["expected_url_part"])