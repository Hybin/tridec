import discord

from src.config import settings
from .client import bot


@bot.tree.command(name="webhook", description="Create the webhook URL for TradingView alerts")
async def webhook(interaction: discord.Interaction):
    """创建 TradingView 警报的 Webhook URL"""
    webhook_url = f"{settings.tridec_host_url}/api/webhook/tradingview/{interaction.user.id}"
    
    await interaction.response.send_message(webhook_url)
