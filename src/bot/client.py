import discord
import asyncio
from src.config import settings
from src.services.llm_service import LLMService

class ForumBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        super().__init__(intents=intents)
        self.llm_service = LLMService()

    async def on_ready(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})')
        print('------')

    async def on_thread_create(self, thread: discord.Thread):
        """
        Triggered when a new thread is created (e.g., a new post in a forum channel).
        """
        if thread.parent_id != settings.target_forum_channel_id:
            return
        
        print(f"Processing new thread: {thread.name} (ID: {thread.id})")
        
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
                        print("Could not find starter message for thread.")
                        return

            if message.author.bot:
                return

            # Extract text and images
            content = f"{thread.name}\n\n{message.content}" # Include title in context
            image_urls = []
            for attachment in message.attachments:
                if attachment.content_type and attachment.content_type.startswith('image/'):
                    image_urls.append(attachment.url)
            
            print(f"Generating reply for thread: {thread.name}")
            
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
            print(f"Error processing thread {thread.id}: {e}")

bot_client = ForumBot()
