from sanic import Blueprint

from .webhook import webhook


api = Blueprint.group(webhook, url_prefix="/api")
