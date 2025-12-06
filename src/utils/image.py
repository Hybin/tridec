import aiohttp
import base64
import io

from PIL import Image
from sanic.log import logger

async def download_and_encode_image(url):
    """下载图片并转换为base64编码"""
    try:
        logger.debug(f"Downloading image: {url}")

        # 使用aiohttp下载图片
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=10) as response:
                if response.status == 200:
                    # 读取图片数据
                    image_data = await response.read()

                    # 使用PIL检查和处理图片
                    image = Image.open(io.BytesIO(image_data))

                    # 压缩图片以减小base64大小（可选）
                    max_size = (1024, 1024)
                    image.thumbnail(max_size)

                    # 保存为JPEG以进一步减小大小
                    buffer = io.BytesIO()
                    image_format = "PNG"
                    image.save(buffer, format=image_format, quality=85)
                    processed_data = buffer.getvalue()

                    # 转换为base64
                    base64_encoded = base64.b64encode(processed_data).decode("utf-8")

                    # 返回data URL格式
                    mime_type = f"image/{image_format.lower()}"
                    data_url = f"data:{mime_type};base64,{base64_encoded}"

                    logger.debug(
                        f"Successfully encoded image to base64, size: {len(base64_encoded)} chars"
                    )
                    return data_url
                else:
                    logger.error(f"Failed to download image: HTTP {response.status}")
                    return None
    except Exception as e:
        logger.error(f"Error processing image {url}: {e}")
        return None
