from playwright.sync_api import expect
from fixtures.logging_fixture import logger
from utils.Assertions.assertion import Assertion

_NO_VIOLATIONS = "no violations"  # expected value of assert_no_violations, so PASS and FAIL compare the same text
_DEFAULT_TIMEOUT = 10000  # milliseconds a retrying assertion waits before it fails
_READ_TIMEOUT = 1000  # milliseconds to read an actual value for a FAIL line


def _read_now(read, default: str = "<not found>"):
    """
    Read a value for a FAIL line, without letting a missing element raise first.

    Args:
        read: A function that reads the value, e.g. lambda: element.locator.inner_text(timeout=_READ_TIMEOUT).
        default: What the FAIL line shows when the value can't be read.

    Returns:
        The value, or `default`.
    """
    try:
        return read()
    except Exception:
        return default


def log_information(description: str):
    """
    Log a test step, e.g. 'Login with valid credentials.'

    Args:
        description (str): The description of the test step.
    """
    BaseTest().log_information(description=description)


def assert_equal(description, expected, actual):
    """
    Call assert_equal method of BaseTest class
    """
    BaseTest().assert_equal(description=description, expected=expected, actual=actual)


def assert_displayed(description, element, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_displayed method of BaseTest class
    """
    BaseTest().assert_displayed(description=description, element=element, timeout=timeout)


def assert_text(description: str, element, expected: str, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_text method of BaseTest class
    """
    BaseTest().assert_text(description=description, element=element, expected=expected, timeout=timeout)


def assert_http_ok(description: str, response):
    """
    Call assert_http_ok method of BaseTest class
    """
    BaseTest().assert_http_ok(description=description, response=response)


def assert_url(description: str, page, expected_url: str, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_url method of BaseTest class
    """
    BaseTest().assert_url(description=description, page=page, expected_url=expected_url, timeout=timeout)


def assert_count(description: str, element, expected: int, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_count method of BaseTest class
    """
    BaseTest().assert_count(description=description, element=element, expected=expected, timeout=timeout)


def assert_checked(description: str, element, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_checked method of BaseTest class
    """
    BaseTest().assert_checked(description=description, element=element, timeout=timeout)


def assert_unchecked(description: str, element, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_unchecked method of BaseTest class
    """
    BaseTest().assert_unchecked(description=description, element=element, timeout=timeout)


def assert_selected(description: str, element, expected_value: str, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_selected method of BaseTest class
    """
    BaseTest().assert_selected(description=description, element=element, expected_value=expected_value,
                               timeout=timeout)


def assert_hidden(description: str, element, timeout: int = _DEFAULT_TIMEOUT):
    """
    Call assert_hidden method of BaseTest class
    """
    BaseTest().assert_hidden(description=description, element=element, timeout=timeout)


def assert_no_violations(description: str, violations: list[str]):
    """
    Call assert_no_violations method of BaseTest class
    """
    BaseTest().assert_no_violations(description=description, violations=violations)


class BaseTest(Assertion):

    @staticmethod
    def log_information(description: str):
        """
        Log a test step, e.g. 'Login with valid credentials.'

        Args:
            description (str): The description of the test step.
        """
        logger.info(description)

    def assert_equal(self, description, expected, actual):
        """
        Assert that two values are equal.

        Args:
            description (str): The description of the assertion.
            expected: The expected value.
            actual: The actual value.
        """
        self.assert_equal_logger(description, expected, actual)

    def assert_displayed(self, description, element, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that an element becomes visible, waiting up to `timeout` ms.

        Logs a PASS line through assert_equal when the element is visible,
        or a FAIL line before re-raising when it is not.

        Args:
            description: What is being verified, e.g. "Verify add to cart button is displayed."
            element: Core element (Button, Label, Input, ...) whose visibility is checked.
            timeout: Maximum time to wait, in milliseconds.

        Raises:
            AssertionError: If the element is not visible within `timeout`.
        """
        try:
            expect(element.locator).to_be_visible(timeout=timeout)
        except AssertionError:
            Assertion.logger_error(description, "visible", "not visible")
            raise
        self.assert_equal(description, True, element.is_visible())

    def assert_text(self, description: str, element, expected: str, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that an element's text equals `expected`, retrying until it matches or `timeout` ms pass.
        Playwright's check (which normalises whitespace) decides PASS; there is no second, stricter comparison.

        Args:
            description: What is being verified.
            element: Core element (Label, Button, ...) whose text is checked.
            expected: Expected text.
            timeout: Maximum time to wait for the text to match, in milliseconds.

        Raises:
            AssertionError: If the text does not match within `timeout`.
        """
        try:
            expect(element.locator).to_have_text(expected, timeout=timeout)
        except AssertionError:
            _actual = _read_now(lambda: element.locator.inner_text(timeout=_READ_TIMEOUT))
            Assertion.logger_error(description, expected, _actual)
            raise
        Assertion.logger_info(description, expected, expected)

    def assert_http_ok(self, description: str, response):
        """
        Assert that an HTTP response succeeded (status 2xx), logging one PASS or FAIL line.
        Checks the status code, not the status text, which is empty over HTTP/2.

        Args:
            description: What is being verified.
            response: Playwright APIResponse.

        Raises:
            AssertionError: If the status is not 2xx; the FAIL line holds the status and the body.
        """
        _actual = f"{response.status} {response.status_text}".strip()
        if response.ok:
            Assertion.logger_info(description, "2xx", _actual)
            return
        Assertion.logger_error(description, "2xx", f"{_actual} | Body: {response.text()}")
        raise AssertionError(f"{description} | Expected: 2xx | Actual: {_actual}")

    def assert_url(self, description: str, page, expected_url: str, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that the page URL equals `expected_url`, retrying until it matches or `timeout` ms pass.

        Args:
            description: The description of the assertion.
            page: The Playwright page.
            expected_url: The expected URL.
            timeout: Maximum time to wait, in milliseconds.

        Raises:
            AssertionError: If the URL does not match within `timeout`.
        """
        try:
            expect(page).to_have_url(expected_url, timeout=timeout)
        except AssertionError:
            Assertion.logger_error(description, expected_url, page.url)
            raise
        self.assert_equal(description, expected_url, page.url)

    def assert_count(self, description: str, element, expected: int, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that a locator matches exactly `expected` elements, retrying until it does or `timeout` ms pass.

        Args:
            description: What is being verified, e.g. "Verify two items are in the cart."
            element: Core element (BaseElement, Button, Label, ...) whose locator matches the items to count.
            expected: Expected number of matching elements.
            timeout: Maximum time to wait for the count to match, in milliseconds.

        Raises:
            AssertionError: If the count does not match within `timeout`.
        """
        try:
            expect(element.locator).to_have_count(expected, timeout=timeout)
        except AssertionError:
            Assertion.logger_error(description, expected, element.get_count())
            raise
        self.assert_equal(description, expected, element.get_count())

    def assert_checked(self, description, element, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that a checkbox or radio button becomes checked, waiting up to `timeout` ms.

        Logs a PASS line through assert_equal when the element is checked,
        or a FAIL line before re-raising when it is not.

        Args:
            description: What is being verified, e.g. "Verify rdo_radio_1 is checked."
            element: Core element (Checkbox, Radio, ...) whose checked state is verified.
            timeout: Maximum time to wait, in milliseconds.

        Raises:
            AssertionError: If the element is not checked within `timeout`.
        """
        try:
            expect(element.locator).to_be_checked(timeout=timeout)
        except AssertionError:
            Assertion.logger_error(description, "checked", "not checked")
            raise
        self.assert_equal(description, True, element.is_checked())

    def assert_unchecked(self, description, element, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that a checkbox or radio button becomes un-checked, waiting up to `timeout` ms.

        Logs a PASS line through assert_equal when the element is un-checked,
        or a FAIL line before re-raising when it is not.

        Args:
            description: What is being verified, e.g. "Verify chk_checkbox_1 is un-checked."
            element: Core element (Checkbox, Radio, ...) whose un-checked state is verified.
            timeout: Maximum time to wait, in milliseconds.

        Raises:
            AssertionError: If the element is not un-checked within `timeout`.
        """
        try:
            expect(element.locator).not_to_be_checked(timeout=timeout)
        except AssertionError:
            Assertion.logger_error(description, "un-checked", "checked")
            raise
        self.assert_equal(description, False, element.is_checked())

    def assert_selected(self, description: str, element, expected_value: str, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that a dropdown's selected value equals `expected_value`, retrying until it matches
        or `timeout` ms pass.

        Args:
            description: What is being verified, e.g. "Verify Option2 is selected."
            element: Dropdown element whose selected value is checked.
            expected_value: Expected value attribute of the selected option, e.g. "option2".
            timeout: Maximum time to wait for the value to match, in milliseconds.

        Raises:
            AssertionError: If the selected value does not match within `timeout`.
        """
        try:
            expect(element.locator).to_have_value(expected_value, timeout=timeout)
        except AssertionError:
            _actual = _read_now(lambda: element.locator.input_value(timeout=_READ_TIMEOUT))
            Assertion.logger_error(description, expected_value, _actual)
            raise
        Assertion.logger_info(description, expected_value, expected_value)

    def assert_hidden(self, description, element, timeout: int = _DEFAULT_TIMEOUT):
        """
        Assert that an element becomes hidden, waiting up to `timeout` ms.

        Logs a PASS line through assert_equal when the element is hidden,
        or a FAIL line before re-raising when it is still visible.

        Args:
            description: What is being verified, e.g. "Verify the text box is hidden."
            element: Core element whose visibility is checked.
            timeout: Maximum time to wait, in milliseconds.

        Raises:
            AssertionError: If the element is still visible after `timeout`.
        """
        try:
            expect(element.locator).to_be_hidden(timeout=timeout)
        except AssertionError:
            Assertion.logger_error(description, "hidden", "visible")
            raise
        self.assert_equal(description, True, element.is_hidden())

    def assert_no_violations(self, description: str, violations: list[str]):
        """
        Assert that a check found no violations. On failure the FAIL line shows how many there are, one per line,
        so every problem is visible in one run.

        Args:
            description: What is being verified, e.g. "Verify every test has its markers."
            violations: One string per violation, e.g.
                "tests/ui/test_login_page.py:44 test_login_quick: no severity marker".
        """
        _actual = _NO_VIOLATIONS if not violations else (
                f"{len(violations)} violation(s):\n  - " + "\n  - ".join(violations))
        self.assert_equal(description, _NO_VIOLATIONS, _actual)
