# URL Shortener - Modular Monolith with NATS

URL shortening service with async analytics using NATS messaging.

## Features

- ✅ Fast URL shortening (5ms redirect)
- ✅ Async click analytics (non-blocking)
- ✅ Event-driven architecture
- ✅ Custom short codes
- ✅ Real-time statistics
- ✅ Modern UI

## Tech Stack

- FastAPI
- PostgreSQL
- NATS
- SQLAlchemy
- Vanilla JS

## Architecture
```
HTTP → Routes → NATS Bus → Handlers → PostgreSQL
                    ↓
            Analytics (async)
```

## Quick Start

### With Docker (Recommended)
```bash
docker-compose up --build
```

Open: http://localhost:8000

### Manual Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start services
docker run --name nats -p 4222:4222 -d nats:2.12-alpine
docker run --name shortener-nats-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=shortener_nats_db \
  -p 5438:5432 -d postgres

# 3. Create .env
DATABASE_URL=postgresql://postgres:postgres@localhost:5438/shortener_nats_db
NATS_URL=nats://localhost:4222
BASE_URL=http://localhost:8000

# 4. Run
uvicorn app.main:app
```

## NATS Events

### Commands (Request-Reply)
- `url.create` - Create short URL
- `url.get` - Get URL by code
- `url.get_all` - List all URLs
- `url.delete` - Delete URL

### Events (Pub-Sub)
- `url.created` - URL created
- `url.clicked` - URL clicked (triggers analytics)
- `url.deleted` - URL deleted

## Key Difference from Traditional

**Traditional:**
```
User clicks → Get URL (5ms)
            → Save click (10ms)  ← BLOCKING
            → Save log (10ms)    ← BLOCKING
            → Redirect (25ms total)
```

**NATS:**
```
User clicks → Get URL (5ms)
            → Redirect (5ms total)  ← IMMEDIATE!
            
(Background async)
            → Save click
            → Save log
```

## Performance

**Redirect time:** ~5ms (5x faster than traditional)

**Analytics:** Non-blocking, processed async

## API Endpoints

- `POST /shorten` - Create short URL
- `GET /urls` - List all URLs
- `GET /stats/{code}` - Get statistics
- `DELETE /urls/{code}` - Delete URL
- `GET /{code}` - Redirect (⚡ instant!)

## Logs Example
```
INFO - ✅ URL created: 4C95
INFO - GET /4C95 HTTP/1.1" 302 Found        ← Redirect!
INFO - 📊 Analytics: Recording click...       ← Background
INFO - ✅ Analytics: Click recorded           ← Async done
```