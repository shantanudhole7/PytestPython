from api.api_base import ApiBase
from pojo.create_order import CreateOrder, Order


class CreateOrderApi(ApiBase):
    """Create-order endpoint: provides the path and the request body; the caller sends the request."""

    _CREATE_ORDER_PATH = "api/ecom/order/create-order"
    _PAYLOAD_FILE = "create_order_api.json"

    def create_order(self) -> str:
        """
        Return the create-order path.

        Returns:
            str: Path for the create-order request, relative to the API base URL.
        """
        return self._CREATE_ORDER_PATH

    def create_order_api_payload_json(self, product_id: str) -> dict:
        """
        Build the create-order request body from data/create_order_api.json.
        Values from the file are used, except the product, which is set here.

        Args:
            product_id: The productId to order.

        Returns:
            dict: Request body for _CREATE_ORDER_PATH.
        """
        _payload = self.load_payload(self._PAYLOAD_FILE)
        _payload["orders"][0]["productOrderedId"] = product_id
        return _payload

    def create_order_api_payload_pojo(self, product_ids: list[str], country: str = Order.country) -> dict:
        """
        Build the create-order request body from the CreateOrder POJO.

        Args:
            product_ids: productIds to order (one order entry per product).
            country: Delivery country for every order entry; the POJO's default if not given.

        Returns:
            dict: Request body for _CREATE_ORDER_PATH.
        """
        _order = CreateOrder(orders=[Order(country=country, productOrderedId=_product_id)
                                     for _product_id in product_ids])
        return _order.to_dict()
