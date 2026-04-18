import asyncio, uuid
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from core.config import llm, checkpoint_store
from core.logger import ConsoleLogger
from tools.adtech_mesh import tools_list, execute_tool_task, check_policy

class TokenTracker:
    """Session-aware counter to prevent infinite reasoning spend."""
    def __init__(self, limit=50000, current_usage=0):
        self.total_tokens = current_usage
        self.limit = limit

    def add_usage(self, response):
        # Extract usage metadata from LangChain/LLM response
        usage = getattr(response, 'usage_metadata', {})
        tokens = usage.get('total_tokens', 0)
        self.total_tokens += tokens
        ConsoleLogger.log_step("usage", f"Cumulative Session Spend: {self.total_tokens} tokens")
        
        if self.total_tokens > self.limit:
            raise Exception("TOKEN_LIMIT_EXCEEDED")

async def reflection_critique(messages, tracker: TokenTracker):
    """Audits the agent's logic while tracking the critique's cost."""
    ConsoleLogger.log_step("reflection", "Auditing reasoning logic...")
    prompt = "Review the audit. Respond 'REFLECT_OK' or list missing steps."
    
    # We include the critique cost in the tracker
    critique = await llm.ainvoke([SystemMessage(content=prompt)] + messages[-2:])
    tracker.add_usage(critique)
    
    return critique.content

async def run_graph(messages, token_limit=30000, initial_tokens=0):
    """The Tier 1 Orchestrator with Token Guardrails and Strict Signaling."""
    ConsoleLogger.header("Orchestration Mesh")
    llm_with_tools = llm.bind_tools(tools_list)
    
    # Initialize tracker with existing usage if resuming
    tracker = TokenTracker(limit=token_limit, current_usage=initial_tokens)
    
    MAX_TURNS = 5
    try:
        for turn in range(MAX_TURNS):
            ConsoleLogger.log_step("loop", f"Turn {turn + 1}/{MAX_TURNS}")
            
            # 1. LLM Invocation
            ai_msg = await llm_with_tools.ainvoke(messages)
            tracker.add_usage(ai_msg)
            messages.append(ai_msg)

            # Case 1: Final Answer reached
            if not ai_msg.tool_calls:
                critique = await reflection_critique(messages, tracker)
                if "REFLECT_OK" in critique or turn == MAX_TURNS - 1:
                    ConsoleLogger.success(f"Audit Validated. Total Tokens: {tracker.total_tokens}")
                    # 🚨 CONTRACT: Return 'COMPLETED' for Gateway Cache Write
                    return {
                        "status": "COMPLETED", 
                        "response": ai_msg.content, 
                        "total_tokens": tracker.total_tokens
                    }
                
                messages.append(HumanMessage(content=f"Fix: {critique}"))
                continue

            # Case 2: Parallel Tool Execution
            data_tasks, policy_call = [], None
            for t in ai_msg.tool_calls:
                if t["name"] == "check_policy":
                    policy_call = t
                else:
                    data_tasks.append(execute_tool_task(t))

            if data_tasks:
                results = await asyncio.gather(*data_tasks)
                for res in [r for r in results if r]: messages.append(res)

            # Case 3: Governance Gate (Human-in-the-Loop)
            if policy_call:
                act_id = f"ACT-{uuid.uuid4().hex[:4].upper()}"
                # Store message state AND current token usage for the bridge
                checkpoint_store[act_id] = {
                    "messages": messages, 
                    "pending_tool": policy_call,
                    "token_usage": tracker.total_tokens
                }
                ConsoleLogger.log_step("tool", f"GATE: PAUSED (ID: {act_id})")
                return {
                    "status": "PAUSED", 
                    "action_id": act_id, 
                    "response": "Awaiting approval.",
                    "current_tokens": tracker.total_tokens
                }
        
    except Exception as e:
        if "TOKEN_LIMIT_EXCEEDED" in str(e):
            ConsoleLogger.error("CRITICAL: Token limit hit. Circuit breaker triggered.")
            return {"status": "FAILED", "response": "Audit aborted: Token budget exceeded."}
        raise e
    
    return {
        "status": "COMPLETED", 
        "response": messages[-1].content, 
        "total_tokens": tracker.total_tokens
    }
