from pydantic import BaseModel


class ReIdEntry(BaseModel):
    placeholder: str
    original: str
    entity_type: str


class ReIdMap(BaseModel):
    session_id: str
    entries: list[ReIdEntry] = []


class SessionEntry(BaseModel):
    session_id: str
    reid_map: ReIdMap
