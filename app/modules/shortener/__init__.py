from app.modules.shortener.routes import router
from app.modules.shortener.handlers import register_shortener_handlers

__all__ = ["router", "register_shortener_handlers"]