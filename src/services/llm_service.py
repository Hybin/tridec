from openai import AsyncOpenAI
from sanic.log import logger

from src.config import settings

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url
        )

    async def generate_reply(self, content: str, image_urls: list[str] = None) -> str:
        """
        Generate a reply using the LLM.
        
        Args:
            content: The text content of the user's message.
            image_urls: A list of URLs to image attachments.
        """
        messages = [
            {"role": "system", "content": settings.system_prompt}
        ]
        
        user_content = [{"type": "text", "text": content}]
        if image_urls:
            for url in image_urls:
                user_content.append({
                    "type": "image_url",
                    "image_url": {"url": url}
                })
        
        messages.append({"role": "user", "content": user_content})
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=messages
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            return "Sorry, I encountered an error while processing your request."
