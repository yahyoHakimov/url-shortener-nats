import nats
from nats.aio.client import Client
import json
from typing import Callable
import logging

logger = logging.getLogger(__name__)

class NATSClient:
    def __init__(self):
        self.nc: Client = None
    
    async def connect(self, servers: list = ["nats://localhost:4222"]):
        try:
            self.nc = await nats.connect(servers=servers)
            logger.info(f"Connected to NATS: {servers}")
        except Exception as e:
            logger.error(f"Failed to connect to NATS: {e}")
            raise
    
    async def disconnect(self):
        if self.nc:
            await self.nc.close()
            logger.info("Disconnected from NATS")
    
    async def publish(self, subject: str, data: dict):
        """Publish event (fire and forget)"""
        try:
            message = json.dumps(data).encode()
            await self.nc.publish(subject, message)
            logger.debug(f"Published to {subject}: {data}")
        except Exception as e:
            logger.error(f"Failed to publish to {subject}: {e}")
    
    async def request(self, subject: str, data: dict, timeout: float = 2.0) -> dict:
        """Request-reply pattern"""
        try:
            message = json.dumps(data).encode()
            response = await self.nc.request(subject, message, timeout=timeout)
            return json.loads(response.data.decode())
        except Exception as e:
            logger.error(f"Request to {subject} failed: {e}")
            raise
    
    async def subscribe(self, subject: str, handler: Callable):
        """Subscribe to subject"""
        async def message_handler(msg):
            try:
                data = json.loads(msg.data.decode())
                logger.debug(f"Received on {subject}: {data}")
                
                result = await handler(data)
                
                if msg.reply:
                    response = json.dumps(result).encode()
                    await self.nc.publish(msg.reply, response)
                    
            except Exception as e:
                logger.error(f"Error handling {subject}: {e}")
                
                if msg.reply:
                    error = {"error": str(e)}
                    await self.nc.publish(msg.reply, json.dumps(error).encode())
        
        await self.nc.subscribe(subject, cb=message_handler)
        logger.info(f"Subscribed to {subject}")

nats_client = NATSClient()