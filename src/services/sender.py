import aiohttp

from sanic.log import logger

from src.config import settings

async def send_to_discord_webhook(data: dict):
    """
    Forward data to Discord via Webhook.
    If the data matches Discord Webhook format, send as is.
    Otherwise, wrap it in a simple message.
    """
    webhook_url = settings.tradingview_discord_webhook_url
    
    # Simple logic: if 'content' or 'embeds' is present, assume it's ready for Discord
    if "content" in data or "embeds" in data:
        payload = data
    else:
        # Wrap arbitrary JSON data into a code block or a specific format
        # For TradingView, users often send specific JSON variables.
        # We'll try to make it look nice.
        description = "\n".join([f"**{k}**: {v}" for k, v in data.items()])
        payload = {
            "embeds": [{
                "title": "TradingView Alert",
                "description": description,
                "color": 0x00ff00  # Green
            }]
        }

    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(webhook_url, json=payload, ssl=not settings.debug) as response:
                if response.status >= 400:
                    logger.error(f"Failed to send webhook: {response.status} {await response.text()}")
                response.raise_for_status()
        except Exception as e:
            logger.error(f"Error sending webhook: {e}")
            raise
