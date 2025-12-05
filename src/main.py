from src.web.app import create_app
from src.config import settings

app = create_app()

if __name__ == "__main__":
    # Sanic v22+ uses single_process=True to allow better loop sharing in dev mode if needed,
    # but standard run should work fine for async tasks.
    app.run(host=settings.host, port=settings.port, debug=True, auto_reload=True)
