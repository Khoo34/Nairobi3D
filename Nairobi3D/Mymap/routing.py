from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path("ws/map/$", consumers.MapDataConsumer.as_asgi()),
]