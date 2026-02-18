from app.core.nats_client import nats_client
from app.core.events import URLEvents, AnalyticsEvents
from app.modules.analytics.service import analytics_service
from app.database import SessionLocal
import logging

logger = logging.getLogger(__name__)

async def on_url_clicked(data: dict):
    """
    ⚡ KEY NATS BENEFIT!
    
    This handler runs AFTER redirect already happened!
    
    Traditional version:
        1. Get URL
        2. Save click  ← BLOCKS REDIRECT
        3. Redirect
        Total: ~50ms
    
    NATS version:
        1. Get URL
        2. Redirect  ← IMMEDIATE!
        3. (async) Save click  ← Runs here, user already redirected
        Total redirect: ~5ms
    """
    db = SessionLocal()
    try:
        logger.info(f"📊 Analytics: Recording click for URL {data['short_code']}")

        analytics_service.record_click(
            db=db,
            url_id=data["url_id"],
            ip_address=data.get("ip_address"),
            user_agent=data.get("user_agent"),
            referer=data.get("referer")
        )

        logger.info(f"✅ Analytics: Click recorded for {data['short_code']}")
    
    except Exception as e:
        logger.error(f"Failed to record click: {e}")
    
    finally:
        db.close()

async def handle_get_stats(data: dict) -> dict:
    """
    Handle get stats request via NATS
    
    Request:  {"short_code": "abc123"}
    Response: URLStats dict
    """
    db = SessionLocal()
    try:
        stats = analytics_service.get_stats(db, data["short_code"])
        return stats
    
    except Exception as e:
        logger.error(f"Get stats error: {e}")
        raise
    
    finally:
        db.close()

async def register_analytics_handlers():
    """
    Register analytics NATS handlers
    
    on_url_clicked: Pub/Sub (no reply needed)
    handle_get_stats: Request-Reply
    """
    # Pub/Sub: Listen for click events
    await nats_client.subscribe(URLEvents.CLICKED, on_url_clicked)
    
    # Request-Reply: Handle stats requests
    await nats_client.subscribe(AnalyticsEvents.GET_STATS, handle_get_stats)

    logger.info("Analytics NATS handlers registered")