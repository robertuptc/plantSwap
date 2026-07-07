from channels.generic.websocket import AsyncJsonWebsocketConsumer

class ConversationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.listing_id = self.scope["url_route"]["kwargs"]["listing_id"]
        self.group_name = f"conversation_{self.listing_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)