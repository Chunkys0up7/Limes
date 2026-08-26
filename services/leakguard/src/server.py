from fastapi import FastAPI, HTTPException

from src.models import ReIdMap

app = FastAPI(
    title="Limes Leakguard",
    description="Edge session service — re-identification map storage",
    version="0.1.0",
)

_store: dict[str, ReIdMap] = {}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "leakguard", "sessions": len(_store)}


@app.post("/sessions/{session_id}/reid-map", status_code=201)
async def store_reid_map(session_id: str, reid_map: ReIdMap):
    _store[session_id] = reid_map
    return {"session_id": session_id, "entry_count": len(reid_map.entries)}


@app.get("/sessions/{session_id}/reid-map")
async def get_reid_map(session_id: str) -> ReIdMap:
    if session_id not in _store:
        raise HTTPException(status_code=404, detail=f"No re-id map for session {session_id}")
    return _store[session_id]


@app.delete("/sessions/{session_id}/reid-map", status_code=204)
async def delete_reid_map(session_id: str):
    _store.pop(session_id, None)
