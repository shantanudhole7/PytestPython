from dataclasses import replace
from api.api_base import ApiBase
from pojo.create_product import CreateProduct


class CreateProductApi(ApiBase):
    """Add-product endpoint: provides the path and the multipart request body; the caller sends the request."""

    _CREATE_PRODUCT_PATH = "api/ecom/product/add-product"

    def create_product(self) -> str:
        """
        Return the add-product path.

        Returns:
            str: Path for the add-product request, relative to the API base URL.
        """
        return self._CREATE_PRODUCT_PATH

    def create_product_api_payload(self, product: CreateProduct | None = None, **overrides) -> dict:
        """
        Build the create-product request body from the CreateProduct POJO.
        Default values from the POJO are used unless overridden.

        Args:
            product: A ready-made CreateProduct. Defaults are used if not given.
            **overrides: Individual fields to change, e.g. productAddedBy=auth.user_id.

        Returns:
            dict: Multipart request body for _CREATE_PRODUCT_PATH.
        """
        _product = replace(product or CreateProduct(), **overrides)
        return _product.to_multipart()
