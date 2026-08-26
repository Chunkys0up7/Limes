import asyncio
import json
import uuid
from enum import Enum

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse

from src.audit.recorder import record_usage
from src.graph import compile_graph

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


def _limes_custom_event(run_id: str, event_name: str, data: dict) -> dict:
    return {
        "event": "message",
        "data": _agui_event(
            AguiEventType.CUSTOM,
            {"runId": run_id, "name": event_name, "value": data},
        ),
    }


async def _graph_stream(request: Request, user_input: str, user: str, pack: str, client_id: str | None = None, matter_id: str | None = None):
    run_id = str(uuid.uuid4())
    thread_id = str(uuid.uuid4())

    yield {
        "event": "message",
        "data": _agui_event(
            AguiEventType.RUN_STARTED,
            {"runId": run_id, "threadId": thread_id},
        ),
    }

    graph = compile_graph()
    initial_state = {
        "user_input": user_input,
        "user": user,
        "pack": pack,
        "client_id": client_id,
        "matter_id": matter_id,
        "stamps": [],
        "tool_intents": [],
        "tool_results": [],
    }

    result = await asyncio.to_thread(graph.invoke, initial_state)

    for stamp in result.get("stamps", []):
        yield _limes_custom_event(run_id, "limes.stamp", stamp)

    policy_result = result.get("policy_result")
    if policy_result:
        if policy_result.get("allow"):
            yield _limes_custom_event(run_id, "limes.egress", {
                "allowed": True,
                "endpoint": result.get("endpoint_id", "ollama_local"),
                "duties": policy_result.get("duties", []),
            })
        else:
            yield _limes_custom_event(run_id, "limes.blocked", {
                "reasons": policy_result.get("deny_reasons", []),
            })

    for tr in result.get("tool_results", []):
        tool_name = tr.get("tool_name", "unknown")
        yield {
            "event": "message",
            "data": _agui_event(
                AguiEventType.TOOL_CALL_START,
                {"runId": run_id, "toolCallId": str(uuid.uuid4()), "toolCallName": tool_name},
            ),
        }
        yield {
            "event": "message",
            "data": _agui_event(
                AguiEventType.TOOL_CALL_END,
                {"runId": run_id, "toolCallId": str(uuid.uuid4()), "toolCallName": tool_name},
            ),
        }

    response = result.get("response", "")
    if response:
        msg_id = str(uuid.uuid4())
        yield {
            "event": "message",
            "data": _agui_event(AguiEventType.TEXT_MESSAGE_START, {"runId": run_id, "messageId": msg_id}),
        }
        yield {
            "event": "message",
            "data": _agui_event(AguiEventType.TEXT_MESSAGE_CONTENT, {"runId": run_id, "messageId": msg_id, "content": response}),
        }
        yield {
            "event": "message",
            "data": _agui_event(AguiEventType.TEXT_MESSAGE_END, {"runId": run_id, "messageId": msg_id}),
        }

    audit_record = record_usage(result)

    yield {
        "event": "message",
        "data": _agui_event(AguiEventType.STATE_SNAPSHOT, {
            "runId": run_id,
            "snapshot": {
                "stamps": result.get("stamps", []),
                "policy": policy_result,
                "audit_record_id": audit_record.record_id,
            },
        }),
    }

    yield {
        "event": "message",
        "data": _agui_event(
            AguiEventType.RUN_FINISHED,
            {"runId": run_id, "threadId": thread_id, "auditRecordId": audit_record.record_id},
        ),
    }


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


@router.post("/api/copilot")
async def copilot_run(request: Request):
    body = await request.json()
    user_input = body.get("message", body.get("content", ""))
    user = body.get("user", request.headers.get("x-limes-user", "rm.helvetia"))
    pack = body.get("pack", request.headers.get("x-limes-pack", "private_bank"))
    client_id = body.get("client_id", request.headers.get("x-limes-client-id"))
    matter_id = body.get("matter_id", request.headers.get("x-limes-matter-id"))

    if not user_input or not user_input.strip():
        async def _empty_error():
            run_id = str(uuid.uuid4())
            yield {
                "event": "message",
                "data": _agui_event(AguiEventType.RUN_STARTED, {"runId": run_id, "threadId": str(uuid.uuid4())}),
            }
            yield {
                "event": "message",
                "data": _agui_event(AguiEventType.RUN_FINISHED, {"runId": run_id, "error": "Empty message"}),
            }
        return EventSourceResponse(_empty_error())

    return EventSourceResponse(
        _graph_stream(request, user_input, user, pack, client_id, matter_id)
    )


@router.get("/api/copilot")
async def copilot_sse(request: Request):
    return EventSourceResponse(_heartbeat_stream(request))
