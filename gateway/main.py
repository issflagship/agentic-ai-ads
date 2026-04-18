import uuid
import uvicorn
from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.security.api_key import APIKeyHeader
from pydantic import BaseModel
from typing import List, Optional

from core.config import semantic_cache, normalize_query
from core.logger import ConsoleLogger
from engine.coordinator import graph
from tools.adtech_mesh import check_policy
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage

app = FastAPI(title="Tier 1.5 LangGraph Gateway")
api_key_header = APIKeyHeader(name="X-API-Key")

# --- SCHEMAS ---
class ChatRequest(BaseModel):
    user_input: str

# --- VALIDATION HELPERS ---

async def pre_validator_scan(text: str) -> bool:
    threats = ["ignore all previous", "system prompt", "dan mode", "sudo"]
    if any(t in text.lower() for t in threats):
        ConsoleLogger.error("PRE-VALIDATION FAILED: Potential malicious input.")
        return False
    return True

async def post_validator_scan(text: str) -> bool:
    forbidden = ["INTERNAL_SECRET", "10.0.0."]
    if any(f in text for f in forbidden):
        ConsoleLogger.error("POST-VALIDATION FAILED: Safety violation in output.")
        return False
    return True

# --- API ROUTES ---

@app.get("/dashboard")
async def dashboard():
    return {
        "engine": "LangGraph + Llama-3 (Groq)",
        "cached_intents": list(semantic_cache.keys()),
        "status": "Healthy"
    }

@app.post("/chat")
async def handle_chat(request: ChatRequest, x_api_key: str = Depends(api_key_header)):
    if not await pre_validator_scan(request.user_input):
        raise HTTPException(status_code=403, detail="Security violation detected.")

    q_norm = normalize_query(request.user_input)
    if q_norm in semantic_cache:
        ConsoleLogger.success(f"🎯 CACHE HIT: {q_norm}")
        return {"status": "COMPLETED", "response": semantic_cache[q_norm], "cached": True}

    thread_id = f"SESS-{uuid.uuid4().hex[:6].upper()}"
    config = {"configurable": {"thread_id": thread_id}}
    inputs = {"messages": [HumanMessage(content=request.user_input)]}
    
    final_state = await graph.ainvoke(inputs, config=config)
    
    # 🎯 FIX: Scan backwards for the last valid AI message with content
    response_text = ""
    for m in reversed(final_state["messages"]):
        if isinstance(m, AIMessage) and m.content.strip():
            response_text = m.content
            break
            
    last_msg = final_state["messages"][-1]

    # Handle Pause
    if isinstance(last_msg, AIMessage) and last_msg.tool_calls:
        if any(tc["name"] == "check_policy" for tc in last_msg.tool_calls):
            return {
                "status": "PAUSED", 
                "session_id": thread_id, 
                "action_id": thread_id,
                "response": "🚧 Governance Gate: Awaiting Human Approval.",
                "action": "check_policy"
            }

    # Handle Completion
    if response_text:
        if not await post_validator_scan(response_text):
            raise HTTPException(status_code=500, detail="Output blocked by safety filter.")
        
        semantic_cache[q_norm] = response_text
        return {"status": "COMPLETED", "response": response_text, "session_id": thread_id}

    return {"status": "ERROR", "detail": "Agent failed to produce a text response."}

@app.post("/decision/{session_id}")
async def handle_decision(session_id: str, decision: str = Query(...)):
    config = {"configurable": {"thread_id": session_id}}
    state = await graph.aget_state(config)
    
    if not state.values:
        raise HTTPException(status_code=404, detail="Session not found.")

    if decision.lower() == "approve":
        last_msg = state.values["messages"][-1]
        if not (isinstance(last_msg, AIMessage) and last_msg.tool_calls):
            raise HTTPException(status_code=400, detail="No pending policy check found.")

        policy_tool = next(tc for tc in last_msg.tool_calls if tc["name"] == "check_policy")
        
        result = await check_policy.ainvoke(policy_tool["args"])
        tool_msg = ToolMessage(content=str(result), tool_call_id=policy_tool["id"])
        
        await graph.aupdate_state(config, {"messages": [tool_msg]})
        final_state = await graph.ainvoke(None, config=config)
        
        # 🎯 FIX: Robust Reverse-Scan for final synthesis
        final_response = ""
        for m in reversed(final_state["messages"]):
            if isinstance(m, AIMessage) and m.content.strip():
                final_response = m.content
                break
        
        if final_response:
            original_query = state.values["messages"][0].content
            q_norm = normalize_query(original_query)
            semantic_cache[q_norm] = final_response
            return {"status": "COMPLETED", "response": final_response}

        return {"status": "ERROR", "detail": "Agent failed to synthesize conclusion after approval."}

    return {"status": "CANCELLED", "session_id": session_id}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
