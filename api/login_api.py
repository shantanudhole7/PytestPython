from api.api_base import ApiBase
from config.config import APIUSEREMAIL, APIUSERPASSWORD


class LoginApi(ApiBase):
    """Login endpoint: provides the path and request body; the caller sends the request."""

    _LOGIN_PATH = "api/ecom/auth/login"

    def login(self) -> str:
        """
        Return the login path.

        Returns:
            str: Path for the login request, relative to the API base URL.
        """
        return self._LOGIN_PATH

    def login_api_payload(self) -> dict:
        """
        Build the login request body from the API credentials in .env.

        Returns:
            dict: Request body for _LOGIN_PATH.
        """
        return {"userEmail": APIUSEREMAIL, "userPassword": APIUSERPASSWORD}
