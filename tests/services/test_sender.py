import pytest
from typing import Dict

from src.services.sender import send_to_discord_webhook
from src.config import settings


@pytest.fixture
def message() -> Dict[str, str]:
    return {
        "content": "📈 价格穿越 150 均线警报！\n交易对：KITEUSDT\n方向：0.0979 - 0.0962\n价格：0.0962\n时间：2025-12-06T09:00:00Z\n周期：4h"
    }


@pytest.mark.asyncio
async def test_send_to_discord_webhook(message: Dict[str, str]):
    await send_to_discord_webhook(message)
