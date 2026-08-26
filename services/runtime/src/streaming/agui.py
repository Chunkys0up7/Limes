import asyncio
import json
import uuid
from enum import Enum

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse

router = APIRouter()


class AguiEventType(str, Enum):
    RUN_STARTED = "RUN_STARTED"
    RUN_FINISHED = "RUN_FINISHED"
    TEXT_MESSAGE_START = "TEXT_MESSAGE_START"
    TEXT_MESSAGE_CONTENT = "TEXT_MESSAGE_CONTENT"
    TEXT_MESSAGE_END = "TEXT_MESSAGE_END"
    TOOL_CALL_START = "TOOL_CALL_START"
    TOOL_CALL_END = "TOOL_CALL_END"
    STATE_SNAPSHOT = "STATE_SNAPSHOT"
    CUSTOM = "CUSTOM"


def _agui_event(event_type: AguiEventType, data: dict) -> str:
    payload = {"type": event_type.value, **data}
    return json.dumps(payload)


async def _heartbeat_stream(request: Request):
    run_id = str(uuid.uuid4())
    thread_id = str(uuid.uuid4())

    yield {
        "event": "message",
        "data": _agui_event(
            AguiEventType.RUN_STARTED,
            {"runId": run_id, "threadId": thread_id},
        ),
    }

    while True:
        if await request.is_disconnected():
            break

        yield {
            "event": "message",
            "data": _agui_event(
                AguiEventType.STATE_SNAPSHOT,
                {
                    "runId": run_id,
                    "snapshot": {"status": "idle", "stamps": []},
                },
            ),
        }

        await asyncio.sleep(15)


@router.get("/api/copilot")
async def copilot_sse(request: Request):
    return EventSourceResponse(_heartbeat_stream(request))
