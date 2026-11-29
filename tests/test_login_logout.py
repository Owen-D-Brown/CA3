from playwright.sync_api import sync_playwright

from app import create_app
import pytest

"""
HTTP status codes used in login/logout tests:
    200 OK: request completed successfully.
    302 Found: redirect, usually to login or home after an action.
    400 Bad Request: submitted login data was invalid or malformed.
    401 Unauthorized: login failed or the user is not authenticated.
"""

@pytest.fixture
def server():
    server = create_app("sqlite:///database_testing.db")
    with server.test_client() as test_client:
        yield test_client

def test_me():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        page.goto("127.0.0.1:5000")
        page.pause()
        page.get_by_role("button", name="Go to Login")
        page.wait_for_load_state("load")
