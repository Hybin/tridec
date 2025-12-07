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
        self.tree = app_commands.CommandTree(self)
        
    async def on_ready(self):
        logger.info(f'Logged in as {self.user} (ID: {self.user.id})')
        logger.info('------')

        guide = discord.Object(id=settings.guide_id)
        self.tree.copy_global_to(guild=guide)
        commands = await self.tree.sync(guild=guide)

        logger.info(f"{len(commands)} Commands Synced.")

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

bot = TridecBot()

# Import commands to register them with the bot
from . import commands
