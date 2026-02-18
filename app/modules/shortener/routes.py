from fastapi import APIRouter, Request, HTTPException, status
from fastapi.responses import RedirectResponse
from app.core.nats_client import nats_client
from app.core.events import URLEvents, AnalyticsEvents
from app.modules.shortener.schemas import URLCreate, URLResponse, URLStats

router = APIRouter(tags=["URL Shortener"])

@router.post("/shorten", response_model=URLResponse)
async def create_short_url(url_data: URLCreate):
    """
    Shorten a URL via NATS
    
    HTTP → NATS request → Handler → DB → Response
    """
    try:
        response = await nats_client.request(URLEvents.CREATE, {
            "url": url_data.url,
            "custom_code": url_data.custom_code
        })
        
        if "error" in response:
            raise HTTPException(status_code=400, detail=response["error"])
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/urls", response_model=list[URLResponse])
async def get_all_urls():
    """Get all shortened URLs via NATS"""
    try:
        response = await nats_client.request(URLEvents.GET_ALL, {})
        
        if "error" in response:
            raise HTTPException(status_code=400, detail=response["error"])
        
        return response.get("urls", [])
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/stats/{short_code}", response_model=URLStats)
async def get_url_stats(short_code: str):
    """Get URL statistics via NATS"""
    try:
        response = await nats_client.request(AnalyticsEvents.GET_STATS, {
            "short_code": short_code
        })
        
        if "error" in response:
            raise HTTPException(status_code=404, detail=response["error"])
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.delete("/urls/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_url(short_code: str):
    """Delete URL via NATS"""
    try:
        response = await nats_client.request(URLEvents.DELETE, {
            "short_code": short_code
        })
        
        if "error" in response:
            raise HTTPException(status_code=404, detail=response["error"])
        
        return None
    
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/{short_code}")
async def redirect_to_url(short_code: str, request: Request):
    """
    ⚡ KEY DIFFERENCE FROM TRADITIONAL VERSION!
    
    Traditional: Blocks redirect while saving click
    
    NATS version:
      1. Get URL from DB
      2. Publish click event (NON-BLOCKING)
      3. Redirect immediately!
      
    Analytics handled async by analytics module
    """
    try:
        # Get URL via NATS
        response = await nats_client.request(URLEvents.GET, {
            "short_code": short_code
        })
        
        if "error" in response:
            raise HTTPException(status_code=404, detail="Short URL not found")
        
        # ⚡ Publish click event ASYNC (non-blocking!)
        await nats_client.publish(URLEvents.CLICKED, {
            "url_id": response["id"],
            "short_code": short_code,
            "ip_address": request.client.host,
            "user_agent": request.headers.get("user-agent"),
            "referer": request.headers.get("referer")
        })
        
        # Redirect IMMEDIATELY (don't wait for analytics)
        return RedirectResponse(response["original_url"], status_code=302)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=404, detail="Short URL not found")