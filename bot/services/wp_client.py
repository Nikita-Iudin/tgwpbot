import logging
import secrets
import string
from dataclasses import dataclass

import aiohttp

from config import settings

logger = logging.getLogger(__name__)


@dataclass
class WPUser:
    first_name: str
    last_name: str
    phone: str
    email: str


class WordPressClient:
    def __init__(self) -> None:
        self.base_url = settings.wp_url.rstrip("/")
        self._token: str | None = None
        self._session: aiohttp.ClientSession | None = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def _get_token(self) -> str:
        if self._token:
            return self._token

        session = await self._get_session()
        url = f"{self.base_url}/wp-json/jwt-auth/v1/token"
        payload = {
            "username": settings.wp_jwt_user,
            "password": settings.wp_jwt_password,
        }

        async with session.post(url, data=payload) as resp:
            if resp.status != 200:
                text = await resp.text()
                logger.error("JWT auth failed: %s", text)
                raise RuntimeError(f"JWT auth failed: {resp.status}")
            data = await resp.json()
            self._token = data["token"]
            return self._token

    async def _auth_headers(self) -> dict[str, str]:
        token = await self._get_token()
        return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    async def check_email_exists(self, email: str) -> bool:
        session = await self._get_session()
        headers = await self._auth_headers()
        url = f"{self.base_url}/wp-json/wp/v2/users"
        params = {"search": email}

        async with session.get(url, headers=headers, params=params) as resp:
            if resp.status != 200:
                logger.warning("Email check failed: %s", resp.status)
                return False
            data = await resp.json()
            for user in data:
                if user.get("email", "").lower() == email.lower():
                    return True
            return False

    async def create_user(self, user: WPUser) -> dict:
        session = await self._get_session()
        headers = await self._auth_headers()
        url = f"{self.base_url}/wp-json/wp/v2/users"

        password = self._generate_password()
        payload = {
            "username": user.email,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "password": password,
            "roles": ["people"],
            "meta": {
                "phone": user.phone,
            },
        }

        async with session.post(url, headers=headers, json=payload) as resp:
            data = await resp.json()

            if resp.status == 201:
                logger.info("User created in WP: id=%s email=%s", data.get("id"), user.email)
                return {"success": True, "user_id": data.get("id"), "data": data}

            error_code = data.get("code", "unknown")
            error_msg = data.get("message", "Unknown error")
            logger.error("WP create user failed: %s — %s", error_code, error_msg)

            if error_code == "existing_user_email":
                return {"success": False, "error": "email_exists", "message": "Этот e-mail уже зарегистрирован в системе."}

            return {"success": False, "error": error_code, "message": error_msg}

    @staticmethod
    def _generate_password(length: int = 16) -> str:
        alphabet = string.ascii_letters + string.digits + "!@#$%&*"
        return "".join(secrets.choice(alphabet) for _ in range(length))

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()
