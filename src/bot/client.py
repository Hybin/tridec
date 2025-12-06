import discord
import asyncio
from discord import app_commands

from sanic.log import logger

from src.config import settings
from src.services.llm_service import LLMService
from src.utils.ssl import disable_ssl_verification
from src.utils.image import download_and_encode_image

class TridecBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        super().__init__(intents=intents)
        self.llm_service = LLMService()
        # 设置命令树
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info('------')
        
        # 同步命令树
        try:
            # 全局同步（所有服务器可见，可能需要1小时传播）
            synced = await self.tree.sync()
            logger.info(f'全局同步了 {len(synced)} 个命令')
        except Exception as e:
            logger.error(f'命令同步失败: {e}')

    @app_commands.command(name="ping", description="测试机器人是否在线")
    async def ping(self, interaction: discord.Interaction):
        """测试机器人是否在线的斜杠命令"""
        await interaction.response.send_message(f"Pong! {round(self.latency * 1000)}ms")
    
    @app_commands.command(name="analyze", description="分析价格走势")
    async def analyze(self, interaction: discord.Interaction, symbol: str, timeframe: str = "5m"):
        """分析指定交易对的价格走势
        
        参数:
        symbol: 交易对符号，例如 BTCUSDT
        timeframe: 时间周期，默认 5m
        """
        await interaction.response.defer(thinking=True)
        
        try:
            content = f"请分析 {symbol} 在 {timeframe} 周期的价格走势"
            reply = await self.llm_service.generate_reply(content, [])
            
            if len(reply) > 2000:
                # 超过Discord消息长度限制，分段发送
                chunks = [reply[i:i+2000] for i in range(0, len(reply), 2000)]
                await interaction.followup.send(chunks[0])
                for chunk in chunks[1:]:
                    await interaction.channel.send(chunk)
            else:
                await interaction.followup.send(reply)
        except Exception as e:
            logger.error(f'分析命令执行失败: {e}')
            await interaction.followup.send("抱歉，分析过程中出现错误，请稍后重试。")

    async def on_thread_create(self, thread: discord.Thread):
        """
        Triggered when a new thread is created (e.g., a new post in a forum channel).
        """
        logger.debug(f"Thread created: {thread.name} (ID: {thread.id}), Parent Channel ID: {thread.parent_id}")
        if thread.parent_id != settings.target_forum_channel_id:
            return

        if "价格分析" not in thread.name:
            return
        
        logger.info(f"Processing new thread: {thread.name} (ID: {thread.id})")
        
        # In some cases, we might need to wait briefly for the message to be available
        await asyncio.sleep(1)

        try:
            # Try to get the starter message
            message = thread.starter_message
            if not message:
                # If not cached, fetch it. In forum channels, the starter message ID is the thread ID.
                try:
                    message = await thread.fetch_message(thread.id)
                except discord.NotFound:
                    # Fallback: fetch history
                    messages = [msg async for msg in thread.history(limit=1, oldest_first=True)]
                    if messages:
                        message = messages[0]
                    else:
                        logger.error("Could not find starter message for thread.")
                        return

            if message.author.bot:
                return

            # Extract text and images
            content = f"{thread.name}\n\n{message.content}" # Include title in context
            image_urls = []
            
            # 处理所有图片附件
            for attachment in message.attachments:
                if attachment.content_type and attachment.content_type.startswith('image/'):
                    # 尝试下载并转换为base64
                    base64_image = await download_and_encode_image(attachment.url)
                    if base64_image:
                        image_urls.append(base64_image)
                    else:
                        # 失败时回退到原始URL
                        logger.warning(f"Falling back to original URL for attachment {attachment.id}")
                        image_urls.append(attachment.url)
            
            logger.info(f"Generating reply for thread: {thread.name}")
            
            async with thread.typing():
                reply = await self.llm_service.generate_reply(content, image_urls)
                # Discord has a message limit of 2000 chars. 
                # If reply is longer, we might need to chunk it. 
                # For simplicity here, we send as one, discord.py might handle error or we truncate.
                # A robust implementation would chunk.
                if len(reply) > 2000:
                    for i in range(0, len(reply), 2000):
                        await thread.send(reply[i:i+2000])
                else:
                    await thread.send(reply)

        except Exception as e:
            logger.error(f"Error processing thread {thread.id}: {e}")


if settings.debug:
    disable_ssl_verification()

bot_client = TridecBot()
