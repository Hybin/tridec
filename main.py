import ssl
import certifi

# DEV ONLY: Disable SSL verification globally
# This fixes "CERTIFICATE_VERIFY_FAILED" on local MacOS environments
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

from src.web.app import create_app
from src.config import settings

app = create_app()

if __name__ == "__main__":
    app.run(host=settings.host, port=settings.port, debug=settings.debug, auto_reload=True)
