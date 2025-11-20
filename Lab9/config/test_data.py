BASE_URL = "https://vag.forums.services"

SELENIUM_GRID_URL = "http://localhost:4444/wd/hub"
SELENIUM_GRID_FIREFOX_URL = "http://localhost:4445/wd/hub"
BROWSERS = ["chrome", "firefox"]


REGISTER_DATA = {
    "valid": {
        "email": "auto_test_user@example.com",
        "password": "StrongPass!123",
        "birthday": "",
        "success_url_contains": "/login",
    }
}

LOGIN_DATA = {
    "valid": {
        "email": "auto_test_user@example.com",
        "password": "StrongPass!123",
        "expected_username_fragment": "auto_test_user",
    }
}


CATEGORY_DATA = {
    "from_main_to_category": {
        "category_link_text": "Seat",
        "expected_h1_text": "VAG Seat",
    }
}


TOPIC_DATA = {
    "from_main_to_topic": {
        "expected_url_part": "/seat/VAG-Seat-kak-soxranit-nastroiki-v-multimedia-rnd-jjngt",
    }
}