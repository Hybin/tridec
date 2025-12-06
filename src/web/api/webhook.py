from sanic import Blueprint, response
from src.services.sender import send_to_discord_webhook


webhook = Blueprint("webhook", url_prefix="/webhook")


@webhook.post("/tradingview")
async def handle_tradingview(request):
    """处理来自TradingView的webhook请求"""
    data = request.json
    if not data:
        return response.json({"status": "error", "message": "No JSON payload received"}, status=400)
        
    try:
        await send_to_discord_webhook(data)
        return response.json({"status": "success"})
    except Exception as e:
        return response.json({"status": "error", "message": str(e)}, status=500)
