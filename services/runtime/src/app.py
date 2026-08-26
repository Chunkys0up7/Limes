from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from src.config import settings
from src.streaming.agui import router as agui_router

app = FastAPI(
    title="Limes Runtime",
    description="LangGraph CaMeL-lite agent + AG-UI streaming endpoint",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(agui_router)


@app.get("/", response_class=HTMLResponse)
async def root():
    return """<!DOCTYPE html>
<html><head><title>Limes Runtime</title>
<style>body{font-family:Inter,system-ui,sans-serif;max-width:640px;margin:80px auto;color:#1a1a1a;line-height:1.6}
h1{color:#01696F}a{color:#01696F}code{background:#f0f0f0;padding:2px 6px;border-radius:3px}
.status{display:inline-block;background:#2E7D32;color:#fff;padding:2px 10px;border-radius:12px;font-size:13px}</style>
</head><body>
<h1>Limes Runtime</h1>
<p><span class="status">running</span></p>
<p>CaMeL-lite agent pipeline with AG-UI streaming.</p>
<ul>
<li><a href="/health">/health</a> — service health check</li>
<li><a href="/docs">/docs</a> — OpenAPI interactive docs</li>
<li><code>POST /api/copilot</code> — AG-UI SSE streaming endpoint</li>
<li><code>GET /api/copilot</code> — SSE heartbeat</li>
</ul>
<h3>Host Apps</h3>
<ul>
<li><a href="http://localhost:3000/clients/4417">Bank CRM</a> — Client 4417 briefing demo (:3000)</li>
<li><a href="http://localhost:3002/matters/M-2026-0412">Law Matter</a> — M-2026-0412 workspace (:3002)</li>
</ul>
</body></html>"""


@app.get("/health")
async def health():
    return {"status": "ok", "service": "runtime", "tenant": settings.limes_tenant}
