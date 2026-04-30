"""
xrc-lens — XorCist Intelligence Lens
A lightweight flag retrieval API used internally by the XorCist OSINT team.

Author  : Sagnik Ray (@sagnikray) — XorCist
Contact : xorcist.team@proton.me

# -----------------------------------------------------------------------------
# INTERNAL NOTES (do not push with secrets)
# -----------------------------------------------------------------------------
# Old dev key (retired, do not use): xrc_dev_0xDEADBEEFCAFEBABE1337FACADE99
# This was used during local testing in Jan 2025 before Railway deployment.
# Rotated after accidental exposure in a screen recording — lesson learned lol.
# -----------------------------------------------------------------------------
# The production key is loaded from environment. Never hardcode it here again.
# -----------------------------------------------------------------------------
"""

import os
import time
from collections import defaultdict
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

app = FastAPI(
    title="xrc-lens",
    description="XorCist Intelligence Lens — Internal API",
    version="1.2.0",
    docs_url="/docs",
    redoc_url=None,
)

# ---------------------------------------------------------------------------
# Config — loaded from environment
# ---------------------------------------------------------------------------
VALID_KEY   = os.environ.get("XRC_ACCESS_KEY", "<change_me>")
FLAG        = os.environ.get("XRC_FLAG",       "<change_me>")
RATE_LIMIT  = 5        # max attempts per window
WINDOW_SECS = 600      # 10-minute cooldown window

# ---------------------------------------------------------------------------
# In-memory rate limiter (resets on dyno restart — intentional for CTF)
# ---------------------------------------------------------------------------
_attempts: dict = defaultdict(list)

def is_rate_limited(ip: str) -> bool:
    now = time.time()
    _attempts[ip] = [t for t in _attempts[ip] if now - t < WINDOW_SECS]
    if len(_attempts[ip]) >= RATE_LIMIT:
        return True
    _attempts[ip].append(now)
    return False

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
async def root():
    return {
        "tool"    : "xrc-lens",
        "team"    : "XorCist",
        "status"  : "operational",
        "endpoint": "/api/flag",
        "auth"    : "X-Access-Key header required",
    }


@app.get("/api/flag")
async def get_flag(
    request: Request,
    x_access_key: str = Header(..., description="XorCist access key"),
):
    """
    Returns the flag if a valid access key is supplied.
    Rate-limited to 5 attempts per 10 minutes per IP.
    """
    client_ip = request.client.host

    if is_rate_limited(client_ip):
        raise HTTPException(
            status_code=429,
            detail={
                "error"  : "rate_limited",
                "message": "too many invalid attempts — cooldown 10 minutes",
                "hint"   : "the key exists. you just haven't found it yet.",
            },
        )

    if x_access_key != VALID_KEY:
        raise HTTPException(
            status_code=401,
            detail={
                "error"  : "unauthorized",
                "message": "invalid access key",
                "hint"   : "look closer. it was never deleted.",
            },
        )

    return JSONResponse(
        status_code=200,
        content={
            "status" : "success",
            "tool"   : "xrc-lens",
            "team"   : "XorCist",
            "message": "you found it. the photo remembered what the code forgot.",
            "flag"   : FLAG,
        },
    )


@app.get("/api/status")
async def status():
    """Public health check — no auth required."""
    return {
        "status"  : "ok",
        "version" : "1.2.0",
        "uptime"  : "operational",
    }


# ---------------------------------------------------------------------------
# 404 fallback
# ---------------------------------------------------------------------------
@app.exception_handler(404)
async def not_found(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error"  : "not_found",
            "message": "nothing here",
            "tip"    : "check /docs for available endpoints",
        },
    )
