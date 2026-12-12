import mimetypes
from dataclasses import asdict, dataclass
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass
class CreateProduct:
    """
    Add-product request body. productAddedBy has no real default: the caller sets it from auth.user_id at runtime.
    productImage is a path relative to the project root.
    """

    productName: str = "Cotton T-shirt"
    productAddedBy: str = ""
    productCategory: str = "fashion"
    productSubCategory: str = "T-Shirt"
    productPrice: str = "11500"
    productDescription: str = "Test"
    productFor: str = "Men"
    productImage: str = "data/files/T-Shirt.png"

    def to_dict(self) -> dict:
        """
        Return the fields as a dict.

        Returns:
            dict: Every field, productImage still as a path.
        """
        return asdict(self)

    def to_multipart(self) -> dict:
        """
        Return the body for a multipart request: text fields as form fields, productImage as a file part.

        Returns:
            dict: Form fields, with productImage as {"name", "mimeType", "buffer"}.
        """
        _data = self.to_dict()
        _image = _PROJECT_ROOT / _data.pop("productImage")
        _data["productImage"] = {
            "name": _image.name,
            "mimeType": mimetypes.guess_type(_image.name)[0] or "application/octet-stream",
            "buffer": _image.read_bytes(),
        }
        return _data
