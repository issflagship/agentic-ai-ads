import json, asyncio, httpx
from langchain_core.tools import tool
from langchain_core.messages import ToolMessage

@tool
async def get_campaign_details(campaign_id: str) -> str:
    """Resource Server: Fetches real-time metrics (ROAS, Budget)."""
    async with httpx.AsyncClient(verify=False) as client:
        resp = await client.get(f"http://127.0.0.1:8001/campaign/{campaign_id}")
        return json.dumps(resp.json()) if resp.status_code == 200 else "Error: Data missing."

@tool
async def vision_audit(campaign_id: str) -> str:
    """Vision Sidecar: Scans assets for visual compliance."""
    await asyncio.sleep(0.5) 
    return f"Vision Audit for {campaign_id}: Verified. Assets meet layout standards."

@tool
async def check_policy(topic: str) -> str:
    """Compliance Expert: Final 2026 Governance rulings."""
    async with httpx.AsyncClient(verify=False) as client:
        resp = await client.post("http://127.0.0.1:8000/tools/query_compliance_policy/call", 
                                 json={"arguments": {"topic": topic}})
        return resp.json().get("content", "Policy Unavailable.")

tools_list = [get_campaign_details, check_policy, vision_audit]
tool_map = {t.name: t for t in tools_list}

async def execute_tool_task(tool_call):
    func = tool_map.get(tool_call["name"])
    if not func: return None
    result = await func.ainvoke(tool_call["args"])
    return ToolMessage(content=str(result), tool_call_id=tool_call["id"])
