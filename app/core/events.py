"""Event definitions for NATS subjects"""

class URLEvents:
    """URL shortening events"""
    # Commands (request-reply)
    CREATE = "url.create"
    GET = "url.get"
    GET_ALL = "url.get_all"
    DELETE = "url.delete"
    
    # Events (pub-sub)
    CREATED = "events.url.created"
    CLICKED = "events.url.clicked"
    DELETED = "events.url.deleted"

class AnalyticsEvents:
    """Analytics events"""
    RECORD_CLICK = "analytics.record_click"
    GET_STATS = "analytics.get_stats"