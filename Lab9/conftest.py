import os
import platform
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
import requests
from urllib.parse import urlparse, urlunparse

from config.test_data import SELENIUM_GRID_URL, BASE_URL, BROWSERS


def _ensure_grid_available():
    try:
        base = SELENIUM_GRID_URL.rstrip("/")
        if base.endswith("/wd/hub"):
            base = base[: -len("/wd/hub")]
        resp = requests.get(base + "/status", timeout=3)
        if resp.status_code != 200:
            return False
        return True
    except Exception:
        return False


def _choose_browser_param(request):
    env_browser = os.getenv("BROWSER")
    if env_browser:
        normalized = env_browser.strip().lower()
        if normalized in BROWSERS:
            return normalized
    return request.param


def _grid_url_for_browser(browser_name: str) -> str:
    return SELENIUM_GRID_URL


@pytest.fixture
def driver(request, browser_name):
    use_local = False

    headless = os.getenv("HEADLESS", "0") == "1"

    if browser_name == "chrome":
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
    elif browser_name == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("-headless")
    else:
        raise ValueError(f"Unsupported browser: {browser_name}")

    if use_local:
        if browser_name == "chrome":
            drv = webdriver.Chrome(options=options)
        else:
            drv = webdriver.Firefox(options=options)
    else:
        if not _ensure_grid_available():
            raise RuntimeError(
                f"Selenium Grid is not available at {SELENIUM_GRID_URL}. "
                "It is required for these tests. Ensure the Grid is running and reachable."
            )
        grid_url = _grid_url_for_browser(browser_name)
        drv = webdriver.Remote(command_executor=grid_url, options=options)
        caps = getattr(drv, "capabilities", {}) or {}
        actual_name = (
            str(caps.get("browserName") or caps.get("browser_name") or "")
        ).lower()
        expected_name = browser_name.lower()
        if expected_name and expected_name not in actual_name:
            drv.quit()
            raise RuntimeError(
                f"Selenium Grid returned browser '{actual_name}' but "
                f"tests requested '{expected_name}'. "
                "Check your Grid configuration so that distinct Chrome and Firefox "
                "sessions are available."
            )

    drv.maximize_window()
    drv.get(BASE_URL)

    yield drv

    drv.quit()


@pytest.fixture
def browser_name(request):
    return _choose_browser_param(request)


def pytest_generate_tests(metafunc):
    if "browser_name" in metafunc.fixturenames:
        metafunc.parametrize("browser_name", BROWSERS, indirect=True)