import asyncio
from typing import Annotated, TypedDict, List, Union
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, ToolMessage, AIMessage, HumanMessage
from core.config import llm, checkpointer
from tools.adtech_mesh import tools_list, execute_tool_task

# 1. STATE DEFINITION
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], lambda x, y: x + y]

# 2. NODES

async def call_model(state: AgentState):
    """Reasoning Node: LLM analyzes history and synthesizes results."""
    messages = state["messages"]
    
    # 🎯 SYNTHESIS PRESSURE: If the last message is a Tool Result,
    # remind the LLM to provide a human-readable summary.
    if isinstance(messages[-1], ToolMessage):
        messages.append(HumanMessage(content="The policy check is complete. Please provide a final, concise audit summary for the user."))
    
    llm_with_tools = llm.bind_tools(tools_list)
    response = await llm_with_tools.ainvoke(messages)
    return {"messages": [response]}

async def tool_execution_node(state: AgentState):
    """Action Node: Executes background tools in parallel."""
    last_message = state["messages"][-1]
    
    if not isinstance(last_message, AIMessage) or not last_message.tool_calls:
        return {"messages": []}

    data_calls = [tc for tc in last_message.tool_calls if tc["name"] != "check_policy"]
    
    if not data_calls:
        return {"messages": []}

    tasks = [execute_tool_task(tc) for tc in data_calls]
    results = await asyncio.gather(*tasks)
    return {"messages": results}

# 3. ROUTING LOGIC

def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    
    # If it's a ToolMessage, we MUST go back to agent for synthesis
    if isinstance(last_message, ToolMessage):
        return "agent" 

    if isinstance(last_message, AIMessage):
        if last_message.tool_calls:
            if any(tc["name"] == "check_policy" for tc in last_message.tool_calls):
                return "human_gate"
            return "action"
        
        # Only end if the AI actually generated content
        if not last_message.content or len(last_message.content.strip()) < 2:
            return "agent"
            
        return "end"

    return "agent"

# 4. GRAPH CONSTRUCTION
workflow = StateGraph(AgentState)
workflow.add_node("agent", call_model)
workflow.add_node("action", tool_execution_node)

workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "action": "action",
        "human_gate": END,
        "end": END,
        "agent": "agent"
    }
)

workflow.add_edge("action", "agent")
graph = workflow.compile(checkpointer=checkpointer)
