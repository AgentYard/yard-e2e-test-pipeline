"""Auto-generated Chain Executor for E2E Test Pipeline."""
import asyncio
import httpx
from fastapi import FastAPI

app = FastAPI(title="E2E Test Pipeline")

TOKEN = ""
AGENTS = [
    {"id": "n1", "agent_id": "d53429ac-4d02-4c5c-97e1-15b35ffd3ae6", "endpoint": "", "timeout": 30},
    {"id": "n2", "agent_id": "d4292834-8796-4192-b20c-6925c9b78f04", "endpoint": "", "timeout": 30},
    {"id": "n3", "agent_id": "e92da473-5c9f-4b9b-80a3-7f054465c0f4", "endpoint": "", "timeout": 30},
]

EDGES = [
    {"id": "", "source": "n1", "target": "n2", "transform": "passthrough"},
    {"id": "", "source": "n2", "target": "n3", "transform": "passthrough"},
]


async def call_agent(endpoint: str, input_data: dict) -> dict:
    async with httpx.AsyncClient() as client:
        resp = await client.post(endpoint, json={"input": input_data}, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=300)
        resp.raise_for_status()
        return resp.json()


@app.post("/invoke")
async def invoke(input: dict):
    current = input.get("input", input)
    trace = []
    for agent in AGENTS:
        try:
            result = await call_agent(agent["endpoint"], current)
            trace.append({"agent": agent["id"], "status": "completed", "output": result})
            current = result.get("output", result)
        except Exception as e:
            trace.append({"agent": agent["id"], "status": "failed", "error": str(e)})
    return {"output": current, "trace": trace, "status": "completed"}


@app.get("/health")
async def health():
    return {"status": "ok", "engine": "chain_executor", "agents": len(AGENTS)}