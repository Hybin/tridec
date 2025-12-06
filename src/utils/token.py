import base64
import json
import hashlib
from cryptography.fernet import Fernet
from src.config import settings


class TokenUtil:
    @staticmethod
    def _get_cipher():
        # Ensure key is 32 url-safe base64-encoded bytes
        # We derive a 32-byte key from the configured secret_key using SHA256
        key = hashlib.sha256(settings.secret_key.encode()).digest()
        key_b64 = base64.urlsafe_b64encode(key)
        return Fernet(key_b64)

    @staticmethod
    def generate_token() -> str:
        """Encrypts the webhook URL into a safe token string."""
        cipher = TokenUtil._get_cipher()
        # We can add more data here if needed (e.g., timestamp, channel_id)
        data = json.dumps({"url": webhook_url}).encode()
        token = cipher.encrypt(data)
        return token.decode()

    @staticmethod
    def decode_token(token: str) -> str | None:
        """Decrypts the token and returns the webhook URL if valid."""
        try:
            cipher = TokenUtil._get_cipher()
            data = cipher.decrypt(token.encode())
            payload = json.loads(data)
            return payload.get("url")
        except Exception:
            return None
