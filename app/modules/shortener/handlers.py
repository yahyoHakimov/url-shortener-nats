from app.core.nats_client import nats_client
from app.core.events import URLEvents
from app.modules.shortener.service import shortener_service
from app.database import SessionLocal
import logging

logger = logging.getLogger(__name__)

async def handle_create_url(data: dict) -> dict:
    """
    Handle URL creation via NATS
    
    Request:  {"url": "https://...", "custom_code": null}
    Response: URLResponse dict
    """
    db = SessionLocal()
    try:
        url = shortener_service.create_url(
            db,
            original_url=data["url"],
            custom_code=data.get("custom_code")
        )
        
        response = shortener_service.format_response(url)
        
        # Publish event (async) → analytics module listens
        await nats_client.publish(URLEvents.CREATED, {
            "url_id": url.id,
            "short_code": url.short_code,
            "original_url": url.original_url
        })
        
        logger.info(f"✅ URL created: {url.short_code}")
        return response
    
    except Exception as e:
        logger.error(f"Create URL error: {e}")
        raise
    
    finally:
        db.close()

async def handle_get_all_urls(data: dict) -> dict:
    """
    Handle get all URLs via NATS
    
    Request:  {}
    Response: {"urls": [...]}
    """
    db = SessionLocal()
    try:
        urls = shortener_service.get_all_urls(db)
        
        return {
            "urls": [shortener_service.format_response(url) for url in urls]
        }
    
    finally:
        db.close()

async def handle_get_url(data: dict) -> dict:
    """
    Handle get single URL via NATS
    
    Request:  {"short_code": "abc123"}
    Response: URLResponse dict
    """
    db = SessionLocal()
    try:
        url = shortener_service.get_url_by_code(db, data["short_code"])
        return shortener_service.format_response(url)
    
    finally:
        db.close()

async def handle_delete_url(data: dict) -> dict:
    """
    Handle delete URL via NATS
    
    Request:  {"short_code": "abc123"}
    Response: {"status": "deleted"}
    """
    db = SessionLocal()
    try:
        shortener_service.delete_url(db, data["short_code"])
        
        # Publish event
        await nats_client.publish(URLEvents.DELETED, {
            "short_code": data["short_code"]
        })
        
        logger.info(f"🗑️ URL deleted: {data['short_code']}")
        return {"status": "deleted"}
    
    finally:
        db.close()

async def register_shortener_handlers():
    """Register all shortener NATS handlers"""
    await nats_client.subscribe(URLEvents.CREATE, handle_create_url)
    await nats_client.subscribe(URLEvents.GET_ALL, handle_get_all_urls)
    await nats_client.subscribe(URLEvents.GET, handle_get_url)
    await nats_client.subscribe(URLEvents.DELETE, handle_delete_url)
    
    logger.info("Shortener NATS handlers registered")