from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException
from app.models import URL, ClickLog
import os

BASE_URL = os.getenv("BASE_URL", "http://localhost:8004")

class AnalyticsService:

    @staticmethod
    def record_click(db: Session, url_id: int, ip_address: str, user_agent: str, referer: str):
        """
        Record click in database
        
        This runs ASYNC via NATS event
        Redirect already happened before this runs!
        """
        # Update click count
        url = db.query(URL).filter(URL.id == url_id).first()
        if url:
            url.clicks += 1
            db.commit()

        # Save click log
        click_log = ClickLog(
            url_id=url_id,
            ip_address=ip_address,
            user_agent=user_agent,
            referer=referer
        )
        db.add(click_log)
        db.commit()

    @staticmethod
    def get_stats(db: Session, short_code: str) -> dict:
        """Get stats for a short URL"""
        url = db.query(URL).filter(URL.short_code == short_code).first()
        
        if not url:
            raise HTTPException(status_code=404, detail="Short URL not found")

        recent_clicks = db.query(ClickLog).filter(
            ClickLog.url_id == url.id
        ).order_by(desc(ClickLog.clicked_at)).limit(10).all()

        return {
            "id": url.id,
            "original_url": url.original_url,
            "short_code": url.short_code,
            "short_url": f"{BASE_URL}/{url.short_code}",
            "clicks": url.clicks,
            "created_at": url.created_at.isoformat(),
            "recent_clicks": [
                {
                    "clicked_at": click.clicked_at.isoformat(),
                    "ip_address": click.ip_address,
                    "user_agent": click.user_agent,
                    "referer": click.referer
                }
                for click in recent_clicks
            ]
        }

analytics_service = AnalyticsService()