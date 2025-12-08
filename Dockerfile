# 使用官方Python 3.9 slim镜像作为基础
FROM python:3.9-slim AS base

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# 创建虚拟环境
RUN python -m venv /app/.venv

# 安装项目依赖
COPY pyproject.toml .
COPY uv.lock .
RUN pip install --upgrade pip \
    && pip install uv \
    && uv sync --frozen

RUN env > /app/.env

# 复制项目文件
COPY . .

# 暴露应用端口
EXPOSE 8000

# 启动应用
CMD ["python", "main.py"]