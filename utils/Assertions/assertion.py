from playwright.sync_api import APIResponse

from fixtures.logging_fixture import logger


class Assertion:
    """Writes the PASS and FAIL lines of every check, in one format."""

    @staticmethod
    def logger_info(description: str, expected, actual):
        """
        Log a passed check in the standard PASS format.

        Args:
            description (str): What was verified.
            expected: The expected value.
            actual: The actual value.
        """
        logger.info(f"PASS | {description} | Expected: {expected} | Actual: {actual}")

    @staticmethod
    def logger_error(description: str, expected, actual):
        """
        Log a failed check in the standard FAIL format.

        Args:
            description (str): What was verified.
            expected: The expected value.
            actual: The actual value.
        """
        logger.error(f"FAIL | {description} | Expected: {expected} | Actual: {actual}")

    @staticmethod
    def assert_equal_logger(description: str, expected, actual):
        """
        Check that two values are equal, log one PASS or FAIL line, and raise on failure.
        Raises explicitly, not with an assert statement, so the check also runs under python -O.

        Args:
            description (str): The description of the assertion.
            expected: The expected value.
            actual: The actual value.

        Raises:
            AssertionError: If the values differ.
        """
        if expected == actual:
            Assertion.logger_info(description, expected, actual)
            return
        Assertion.logger_error(description, expected, actual)
        raise AssertionError(f"{description} | Expected: {expected} | Actual: {actual}")

    @staticmethod
    def assert_http_ok(description: str, response: APIResponse):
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
