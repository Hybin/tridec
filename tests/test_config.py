import pytest

from src.config import Settings


@pytest.fixture
def settings():
    """创建一个默认的 Settings 实例"""
    return Settings()


def test_settings_discord_bot_token(settings: Settings):
    """测试 Discord 机器人令牌是否正确设置"""
    assert "MTQ0N" in settings.discord_bot_token


def test_settings_system_prompt(settings: Settings):
    """测试系统提示是否正确设置"""
    assert "你是一个精通缠论、价格行为（Price Action）和 ICT 理论的交易者" in settings.system_prompt