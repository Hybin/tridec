# Tridec: Discord Trading & Forum Bot Service

This project provides a unified service for:
1.  **TradingView Alerts Forwarding**: Receives Webhook alerts from TradingView and forwards them to a Discord channel.
2.  **Forum AI Assistant**: Monitors a specific Discord Forum channel and automatically replies to new posts using an OpenAI-compatible LLM (supporting text and images).

## Prerequisites

- Python 3.9+
- A Discord Bot Token
- An OpenAI API Key (or compatible service like DeepSeek, OpenRouter, etc.)
- A Discord Webhook URL (for TradingView alerts)

## Installation

1.  Clone the repository (if applicable) or navigate to the project folder.
    ```bash
    cd tridec
    ```

2.  Install dependencies.
    ```bash
    uv sync
    ```

3.  Configure environment variables.
    Copy `.env.example` to `.env` and fill in your details.
    ```bash
    cp .env.example .env
    ```
    
    **Configuration Guide:**
    - `DISCORD_BOT_TOKEN`: Your Discord Bot token from the Developer Portal.
    - `OPENAI_API_KEY`: Your LLM provider API key.
    - `TRADINGVIEW_DISCORD_WEBHOOK_URL`: The Webhook URL of the channel where you want TradingView alerts to appear.
    - `TARGET_FORUM_CHANNEL_ID`: The ID of the Forum Channel the bot should watch.
    - `SYSTEM_PROMPT`: Custom instructions for the AI (e.g., "Analyze this chart...").

## Usage

Run the service:

```bash
python -m src.main
```

The service will start a Sanic web server (default port 8000) and the Discord Bot simultaneously.

### Setting up TradingView

In your TradingView Alert settings:
1.  Check **Webhook URL**.
2.  Set the URL to: `http://<your-server-ip>:8000/webhook/tradingview`
    (Make sure your server port is exposed or use a tunnel like ngrok for testing).
3.  In the **Message** body, you can send valid JSON. The bot will format it nicely.
    Example JSON Payload in TradingView:
    ```json
    {
      "ticker": "{{ticker}}",
      "price": "{{close}}",
      "action": "BUY",
      "comment": "RSI breakout"
    }
    ```

### Forum Bot
- Ensure the Bot is invited to your server and has permissions to **Read Messages**, **Send Messages**, and **Read Message History** in the target Forum Channel.
- Post a new thread in the monitored forum. The bot will read the initial post (and any images) and reply.

## Maintenance

- **Frameworks**: Built with Sanic (Web) and discord.py (Bot).
- **Architecture**: The Bot runs as a background task within the Sanic event loop.
- **Extensibility**:
    - Edit `src/services/llm_service.py` to change LLM logic.
    - Edit `src/bot/client.py` to add more bot commands or events.
    - Edit `src/web/app.py` to add more Webhook endpoints.
