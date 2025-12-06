import pytest

from src.services.llm_service import LLMService


@pytest.fixture
def llm_service():
    return LLMService()


@pytest.mark.asyncio
async def test_generate_reply(llm_service: LLMService):
    content = "从缠论的视角看，5 分钟级别价格走势第二个中枢明明没有形成背驰，为什么价格发生了反转？"
    reply = await llm_service.generate_reply(content)
    assert reply is not None
    assert isinstance(reply, str)
    print(reply)
