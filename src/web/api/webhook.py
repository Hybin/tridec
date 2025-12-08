from sanic import Blueprint, response
from sanic.log import logger

from src.services.sender import send_to_discord_webhook
from src.bot.client import bot


webhook = Blueprint("webhook", url_prefix="/webhook")


@webhook.post("/tradingview/<user_id>")
async def handle_tradingview(request, user_id: str):
    """处理来自TradingView的webhook请求"""
    # 验证user_id是否为有效的Discord用户ID
    try:
        # 将user_id转换为整数
        user_id_int = int(user_id)
        # 尝试获取用户信息，验证用户ID是否存在
        user = await bot.fetch_user(user_id_int)
        if not user:
            return response.json({"status": "error", "message": "Invalid user ID"}, status=400)
        logger.info(f"Valid user ID: {user_id}, Username: {user.name}")
    except ValueError:
        return response.json({"status": "error", "message": "User ID must be an integer"}, status=400)
    except Exception as e:
        logger.error(f"Failed to validate user ID {user_id}: {e}")
        return response.json({"status": "error", "message": "Invalid or non-existent user ID"}, status=400)
    
    # 验证通过后处理webhook数据
    data = request.json
    if not data:
        return response.json({"status": "error", "message": "No JSON payload received"}, status=400)
        
    try:
        await send_to_discord_webhook(data)
        return response.json({"status": "success"})
    except Exception as e:
        return response.json({"status": "error", "message": str(e)}, status=500)
