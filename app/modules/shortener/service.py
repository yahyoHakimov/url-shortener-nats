from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException, status
from typing import Optional
import os

from app.models import URL
from app.modules.shortener.utils import encode_base62

BASE_URL = os.getenv("BASE_URL", "http://localhost:8004")

class ShortenerService:

    @staticmethod
    def create_url(db: Session, original_url: str, custom_code: Optional[str] = None) -> URL:
        """Create shortened URL"""
        if custom_code:
            # Check if custom code exists
            existing = db.query(URL).filter(URL.short_code == custom_code).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Custom code already in use"
                )
            short_code = custom_code
            db_url = URL(original_url=original_url, short_code=short_code)
            db.add(db_url)
            db.commit()
            db.refresh(db_url)
        else:
            # Auto-generate from ID
            temp_url = URL(original_url=original_url, short_code="temp")
            db.add(temp_url)
            db.flush()
            short_code = encode_base62(temp_url.id + 1000000)
            temp_url.short_code = short_code
            db.commit()
            db.refresh(temp_url)
            db_url = temp_url

        return db_url

    @staticmethod
    def get_url_by_code(db: Session, short_code: str) -> URL:
        """Get URL by short code"""
        url = db.query(URL).filter(URL.short_code == short_code).first()
        if not url:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Short URL not found"
            )
        return url

    @staticmethod
    def get_all_urls(db: Session) -> list[URL]:
        """Get all URLs"""
        return db.query(URL).order_by(desc(URL.created_at)).all()

    @staticmethod
    def delete_url(db: Session, short_code: str):
        """Delete URL"""
        url = db.query(URL).filter(URL.short_code == short_code).first()
        if not url:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Short URL not found"
            )
        db.delete(url)
        db.commit()

    @staticmethod
    def format_response(url: URL) -> dict:
        """Format URL object to response dict"""
        return {
            "id": url.id,
            "original_url": url.original_url,
            "short_code": url.short_code,
            "short_url": f"{BASE_URL}/{url.short_code}",
            "clicks": url.clicks,
            "created_at": url.created_at.isoformat(),
            "expires_at": url.expires_at.isoformat() if url.expires_at else None
        }

shortener_service = ShortenerService()