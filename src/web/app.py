from sanic import Sanic, response
from src.config import settings
from src.services.sender import send_to_discord_webhook
from src.bot.client import bot_client
import asyncio

def create_app() -> Sanic:
    app = Sanic("DiscordService")
    
    @app.post("/webhook/tradingview")
    async def handle_tradingview(request):
        data = request.json
        if not data:
            return response.json({"status": "error", "message": "No JSON payload received"}, status=400)
            
        try:
            await send_to_discord_webhook(data)
            return response.json({"status": "success"})
        except Exception as e:
            return response.json({"status": "error", "message": str(e)}, status=500)

    @app.before_server_start
    async def start_bot(app, loop):
        # Start the bot as a background task
        # We pass the token here. Note: bot.start is a coroutine that runs until the bot is closed.
        app.ctx.bot_task = app.add_task(bot_client.start(settings.discord_bot_token))
        print("Discord Bot task added.")

    @app.before_server_stop
    async def stop_bot(app, loop):
        print("Stopping Discord Bot...")
        await bot_client.close()
        # Wait for the task to complete if needed, but close() usually handles cleanup
        
    return app
