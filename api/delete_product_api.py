from api.api_base import ApiBase


class DeleteProductApi(ApiBase):
    """Delete-product endpoint: builds the path for one product; the caller sends the request."""

    _DELETE_PRODUCT_PATH = "api/ecom/product/delete-product/{product_id}"

    def delete_product_path(self, product_id: str) -> str:
        """
        Build the delete-product URL for the given product.

        Args:
            product_id: The productId returned by add-product.

        Returns:
            str: Path for the delete-product request, relative to the API base URL.
        """
        return self._DELETE_PRODUCT_PATH.format(product_id=product_id)
