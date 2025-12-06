from sanic import Sanic
from sanic.log import logger

from src.config import settings
from src.web.api import api
from src.bot.client import bot_client

def create_app() -> Sanic:
    app = Sanic("Tridec")
    
    # 注册tradingview webhook Blueprint
    app.blueprint(api)

    @app.before_server_start
    async def start_bot(app, loop):
        # Start the bot as a background task
        # We pass the token here. Note: bot.start is a coroutine that runs until the bot is closed.
        app.ctx.bot_task = app.add_task(bot_client.start(settings.discord_bot_token))
        logger.info("Discord Bot task added.")

    @app.before_server_stop
    async def stop_bot(app, loop):
        logger.info("Stopping Discord Bot...")
        await bot_client.close()
        # Wait for the task to complete if needed, but close() usually handles cleanup
        
    return app
