from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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


@app.get("/health")
async def health():
    return {"status": "ok", "service": "runtime", "tenant": settings.limes_tenant}
