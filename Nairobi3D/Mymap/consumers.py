import json
from channels.generic.websocket import AsyncWebsocketConsumer

class MapDataConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        
        await self.channel_layer.group_add("map_updates", self.channel_name)
        await self.accept()
        await self.send(text_data=json.dumps({
            "status": "connected",
            "message": "Connected to 3D map live stream."
        }))
        print("✅ WebSocket connected:", self.channel_name)

    async def disconnect(self, close_code):
       
        await self.channel_layer.group_discard("map_updates", self.channel_name)
        print("❌ WebSocket disconnected:", self.channel_name)

    async def receive(self, text_data):
        
        try:
            data = json.loads(text_data)
            await self.send(text_data=json.dumps({
                "status": "received",
                "data": data
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                "error": f"Failed to parse: {str(e)}"
            }))

    async def send_map_update(self, event):
        
        data = event.get("data", {})
        if isinstance(data, dict):
            await self.send(text_data=json.dumps(data))
        else:
            await self.send(text_data=json.dumps({
                "error": "Invalid map update format"
            }))
