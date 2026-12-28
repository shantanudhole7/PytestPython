from collections.abc import Iterator
from dataclasses import dataclass, field

import pytest
from playwright.sync_api import APIRequestContext, Error as PlaywrightError

from api.create_product_api import CreateProductApi
from api.delete_product_api import DeleteProductApi
from api.login_api import LoginApi
from config.config import APIBASEURL
from fixtures.logging_fixture import logger
from utils.Assertions.assertion import Assertion


@dataclass(frozen=True)
class Auth:
    context: APIRequestContext
    token: str = field(repr=False)
    user_id: str


@pytest.fixture(scope="session")
def api_context(playwright):
    """
    One request context for the whole run, pointed at APIBASEURL, closed at the end.

    Yields:
        APIRequestContext: the context for API requests
    """
    _context = playwright.request.new_context(base_url=APIBASEURL)
    yield _context
    _context.dispose()


@pytest.fixture(scope="session")
def auth(api_context) -> Auth:
    """
    Log in once per run.

    Returns:
        Auth: the request context, token and user id of the session
    """
    _login_api = LoginApi(api_context)
    _response = _login_api.submit_post_api(url=_login_api.login(), data=_login_api.login_api_payload())
    Assertion.assert_http_ok("Verify the login succeeds.", _response)
    _body = _response.json()
    return Auth(context=api_context, token=_body["token"], user_id=_body["userId"])


@pytest.fixture
def create_product(auth, delete_product) -> Iterator[str]:
    """
    Create a product and register it for cleanup.

    Yields:
        str: the id of the new product
    """
    _product_api = CreateProductApi(auth.context)
    _payload = _product_api.create_product_api_payload(productAddedBy=auth.user_id)
    _response = _product_api.submit_post_api(
        url=_product_api.create_product(),
        multipart=_payload,
        headers={"Authorization": auth.token},
    )
    Assertion.assert_http_ok("Verify the product is created.", _response)
    _product_id = _response.json()["productId"]
    delete_product.append(_product_id)
    yield _product_id


@pytest.fixture
def delete_product(auth, request) -> Iterator[list[str]]:
    """
    Collect product ids during the test and delete them afterwards.
    A failed delete is logged as a warning and never fails the test.
    Skipped when the test is marked `skip_teardown`.

    Yields:
        list[str]: the ids to delete after the test.
    """
    _product_ids = []
    yield _product_ids
    if request.node.get_closest_marker("skip_teardown"):
        return
    _delete_api = DeleteProductApi(auth.context)
    for _product_id in _product_ids:
        try:
            _response = _delete_api.submit_delete_api(url=_delete_api.delete_product_path(_product_id),
                                                      headers={"Authorization": auth.token})
            if not _response.ok:
                logger.warning(f"Cleanup: delete failed for product {_product_id}. "
                               f"Status: {_response.status}, Response: {_response.text()}")
        except PlaywrightError as _error:
            logger.warning(f"Cleanup: could not delete product {_product_id}: {_error}")
            continue
