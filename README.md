# xrc-lens

**XorCist Intelligence Lens** — a lightweight internal API tool used by the [XorCist](https://github.com/xorcist) OSINT team for case operations.

> Built for internal use. Deployed on Railway. Source shared for transparency.

---

## Endpoints

| Method | Route | Auth | Description |
|--------|-------|------|-------------|
| GET | `/` | None | Tool info |
| GET | `/api/status` | None | Health check |
| GET | `/api/flag` | ✅ Key | Protected endpoint |
| GET | `/docs` | None | Swagger UI |

---

## Authentication

All protected endpoints require an `X-Access-Key` header:

```bash
curl -H "X-Access-Key: <your_key>" https://xrc-lens.up.railway.app/api/flag
```

Keys are issued internally to XorCist team members only.

---

## Running Locally

```bash
git clone https://github.com/sagnikray/xrc-lens
cd xrc-lens
pip install -r requirements.txt
cp .env.example .env        # fill in your values
uvicorn app.main:app --reload
```

---

## Configuration

| Variable | Description |
|----------|-------------|
| `XRC_ACCESS_KEY` | Access key for protected endpoints |
| `XRC_FLAG` | Response payload for valid requests |

Set these in your Railway/Render dashboard or local `.env`. See `.env.example`.

---

## Rate Limiting

5 failed attempts per IP triggers a 10-minute cooldown.

---

*XorCist — we find what others overlook.*
