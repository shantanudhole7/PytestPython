from dataclasses import asdict, dataclass, field


@dataclass
class Order:
    """One order entry: the product and where it is delivered."""

    country: str = "India"
    productOrderedId: str = ""


@dataclass
class CreateOrder:
    """Create-order request body: one entry per ordered product."""

    orders: list[Order] = field(default_factory=list)

    def to_dict(self) -> dict:
        """
        Return the body as a dict, ready to send as JSON.

        Returns:
            dict: The request body.
        """
        return asdict(self)
