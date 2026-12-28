import pytest

from config.config import BASEURL, PRACTICEURL, WEBFORMURL
from pages.login_page import LoginPage
from pages.practice_page import PracticePage


@pytest.fixture
def login_page(init_page):
    """
    Open the login screen in the shared tab and return its LoginPage.

    Args:
        init_page (Page): the shared tab.

    Returns:
        LoginPage: The LoginPage object.
    """
    _login_page = LoginPage(init_page)
    _login_page.navigate(BASEURL)
    return _login_page


@pytest.fixture
def url():
    """
    Default URL for navigate_url. Override it per test or per class.
    """
    return PRACTICEURL


@pytest.fixture
def navigate_url(init_page, url):
    """
    Open url in the shared tab and return the page.

    Args:
        init_page (Page): the shared tab.
        url: URL to navigate to.

    Returns:
        Page: the shared tab, on url.
    """
    init_page.goto(url, wait_until="domcontentloaded")
    return init_page


@pytest.fixture
def practice_page(init_page):
    """
    Open the Automation Practice page (WEBFORMURL) and return its PracticePage object.

    Args:
        init_page (Page): the shared tab.

    Returns:
        PracticePage: The PracticePage object.
    """
    _practice_page = PracticePage(init_page)
    _practice_page.navigate(WEBFORMURL)
    return _practice_page
