# Agentic-ai-adtech-engine 
A state-gated, multi-modal orchestration mesh for autonomous AdTech operations. Features agentic reflection, vision-based asset auditing, and a semantic caching layer for low-latency, governed AI decision-making.

This project demonstrates a production-grade, agentic AI architecture designed for a high-scale AdTech environment. It leverages Model Context Protocol (MCP) for specialized expert tools and Vector RAG for compliant decision-making.

## 🏛️ Architectural Overview

The system is built on the **Sidecar Design Pattern**, separating reasoning from resource management:

* **Master Gateway (Port 8080):** The orchestration "Brain." Manages the State-Graph, LLM reasoning, and human authorization gates.
* **Policy Expert (Port 8000):** An MCP-compliant sidecar specializing in CAMP 2026 compliance and audit logic.
* **Campaign Resource Server (Port 8001):** The "Source of Truth" for campaign metadata (ROAS, budget, status).
* **Ad/Hardware Expert (Port 8002):** Provides deep-domain specs for GPU clusters and ad delivery hardware.

## 🗺️ Sequence Diagram

The following diagram illustrates the **Asynchronous Orchestration** and **Self-Correction** flow. By utilizing a "Critic-Loop" pattern, we ensure that no decision reaches the surface without being validated against policy constraints.

```mermaid
graph TD
    %% Node Definitions
    START((Start)) --> Agent
    
    Agent["🧠 Agent Node<br/>(LLM Reasoning)"]
    Action["🛠️ Action Node<br/>(Parallel Tool Execution)"]
    HumanGate{{"⚖️ Governance Gate<br/>(PAUSED)"}}
    EndNode(("🏁 Completion<br/>(END)"))

    %% Routing Logic
    Agent --> Router{Check Last Msg}
    
    Router -- "Tool Calls Exist<br/>(Background)" --> Action
    Router -- "Tool Calls Exist<br/>(check_policy)" --> HumanGate
    Router -- "No Tool Calls" --> EndNode
    Router -- "Observation Found" --> Agent

    %% Cycles
    Action --> Agent
    HumanGate -- "User Approves" --> Agent

    %% Styling for Impact
    style HumanGate fill:#f96,stroke:#333,stroke-width:2px,color:#fff
    style Agent fill:#bbf,stroke:#333,stroke-width:2px
    style Action fill:#dfd,stroke:#333,stroke-width:2px
    style START fill:#333,color:#fff
    style EndNode fill:#333,color:#fff
```

## 🚀 Quick Start
* Prerequisites:
Ensure you have Python 3.9+ and a Groq and Pinecone API key.

* Installation & Setup
  * Initialize folders and dummy data with python setup_project.py
  * Install dependencies using pip install -r requirements.txt
  * Configure Security Edit the .env file and add your GROQ_API_KEY and PINECONE_API_KEY
* Data Ingestion (Vector RAG)
Before running the agent, you must seed the knowledge base:
python utils/ingest.py
* Launch the Ecosystem
You can start all services (REST, 2x MCP, and Gateway) with one command:
Bash
python run_all.py
## 🎙️ Key Features
* Decoupled Intelligence: By using MCP servers, we allow the "Policy Expert" and "Ad Expert" to be developed, scaled, and updated independently of the main LLM gateway.

* Vector-RAG Precision: Instead of simple keyword matching, we use local embeddings (all-MiniLM-L6-v2) and Pinecone to perform semantic retrieval, ensuring the agent understands the intent of company policies.

* Operational Safety: The Gateway implements a Human-in-the-Loop pattern. High-risk actions (like pausing a $50k campaign) are staged in a PENDING state and require an explicit /approve call.

* Observability: Each microservice provides detailed logging, allowing us to trace exactly why the agent chose a specific tool or cited a specific policy.

## 🛠️ Testing the Flow
Use the included demo script to simulate a full audit and monetization interaction: bash scripts/demo_script.sh

## ⚡ Performance & Optimization Benchmarks

To ensure enterprise-grade throughput, the engine was refactored from a **Sequential** to a **Parallel Dispatch** architecture. This optimization targets the "Data Acquisition" phase of the agentic loop.

| Metric | Sequential Architecture | Parallel Dispatch (Current) | Improvement |
| :--- | :--- | :--- | :--- |
| **Tool Execution** | Blocking (1-by-1) | **Asynchronous Pool** | -- |
| **Audit Latency** | ~4.2s | **~1.8s** | **57% Reduction** |
| **Token Efficiency** | Standard | **High** (via Semantic Cache) | 100% (on Cache Hit) |
| **Reasoning Turns** | 4-5 Turns | **2-3 Turns** | **Reduced Overhead** |

### 🔍 Optimization Strategy: Parallel Dispatch
In the optimized mesh, the orchestrator identifies independent tool dependencies (e.g., `vision_audit` and `get_campaign_details`) and executes them via a non-blocking `asyncio` event loop. This decouples the total latency from the sum of tool response times to the *maximum* of the slowest tool call.

## 🎯 Professional Showcase

In an enterprise environment, raw AI autonomy is a liability. This engine was built to solve the **"Agentic Drift"** problem—where autonomous agents fail due to a lack of data grounding or security boundaries.

## 🔍 Execution Trace: The "Slow-Thinking" Protocol

Below is a trace of the engine handling a complex audit request. Notice the **Parallel Dispatch** and the **Governance Gate** interruption.

```text
[USER]: "Audit campaign CMP-99 and check if the current ROAS violates the 2026 Q1 Policy."

[SECURITY] 🛡️ Scan Complete: No injection patterns detected. 
[CACHE]    🚀 Miss: Initializing reasoning mesh...

[REASONING] 🧠 Intent identified: [Audit + Policy Check]
[PARALLEL]  ⚡ Dispatching: get_campaign_details(CMP-99)
[PARALLEL]  ⚡ Dispatching: vision_audit(CMP-99)
[TOOL]      ✅ Metrics Received: { "ROAS": 1.8, "Budget": "$50k" }
[VISION]    ✅ Assets Verified: "Ad creative contains no prohibited text."

[REASONING] 🧠 Data gathered. Analyzing against Governance standards...
[TOOL]      ⚠️ GATE TRIGGERED: Awaiting Signature (ID: ACT-B4E2)
[SYSTEM]    ⏸️ Status: PAUSED. Waiting for Human-in-the-loop approval.

... [Operator clicks "APPROVE"] ...

[TOOL]      ✅ Policy Expert: "ROAS 1.8 is BELOW the 2026 Q1 minimum of 2.0."
[REASONING] 🧠 Finalizing ruling...
[COMPLETED] 🏛️ "Audit CMP-99 Failed. ROAS (1.8) is non-compliant with Q1 standards (2.0). 
               Vision audit passed. Recommendation: Pause campaign immediately."
```
### Core Competencies Demonstrated:
* **AI Platform Engineering:** Architected a decoupled service mesh where "Experts" (Vision, Policy, Metrics) operate as independent sidecars.
* **AISec & Governance:** Implemented a Zero-Trust security layer and a state-gated "Human-in-the-Loop" (HITL) protocol for high-stakes decisions.
* **Performance Optimization:** Leveraged Asynchronous Parallel Dispatch and Semantic Caching to achieve sub-2-second audit latencies.
* **Systems Design:** Built a state-graph orchestrator capable of multi-modal reasoning and self-reflection.

> **Hiring Managers:** This project demonstrates the ability to move beyond "Prompt Engineering" into **AI Systems Engineering**—balancing model intelligence with enterprise-grade security, speed, and observability.
