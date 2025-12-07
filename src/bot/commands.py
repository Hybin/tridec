import discord
from sanic.log import logger

from .client import bot


@bot.tree.command(name="ping", description="测试机器人是否在线")
async def ping(interaction: discord.Interaction):
    """测试机器人是否在线的斜杠命令"""
    await interaction.response.send_message(f"Pong! {round(bot.latency * 1000)}ms")


@bot.tree.command(name="analyze", description="分析价格走势")
async def analyze(interaction: discord.Interaction, symbol: str, timeframe: str = "5m"):
    """分析指定交易对的价格走势
    
    参数:
    symbol: 交易对符号，例如 BTCUSDT
    timeframe: 时间周期，默认 5m
    """
    await interaction.response.defer(thinking=True)
    
    try:
        # 使用现有的generate_reply方法
        content = f"请分析 {symbol} 在 {timeframe} 周期的价格走势"
        analysis = await bot.llm_service.generate_reply(content, [])
        
        # 发送分析结果
        await interaction.followup.send(analysis)
        
    except Exception as e:
        logger.error(f"分析价格走势失败: {e}")
        await interaction.followup.send("分析价格走势时出错，请稍后重试。")
