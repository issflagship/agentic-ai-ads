import os, ssl, certifi, urllib3, warnings
from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

# --- CORPORATE SSL BYPASS ---
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context
os.environ['SSL_CERT_FILE'] = certifi.where()

load_dotenv()

app = FastAPI(title="Ad-Discovery-Expert")

class ToolArguments(BaseModel):
    arguments: dict

AD_INVENTORY = [
    {"id": "AD_001", "name": "Nvidia H100 GPU Cluster", "target": "hardware", "copy": "Optimize your LLM inference."},
    {"id": "AD_002", "name": "Pinecone Serverless", "target": "database", "copy": "Scaling vectors? Go serverless."},
    {"id": "AD_003", "name": "Groq LPU Inference", "target": "speed", "copy": "The fastest inference for Agents."}
]

@app.post("/tools/fetch_sponsored_content/call")
async def fetch_ad(args: ToolArguments):
    intent = args.arguments.get("user_intent", "")
    print(f"💰 Ad Tool: Searching for: '{intent}'")
    
    matches = [f"{ad['name']}: {ad['copy']}" for ad in AD_INVENTORY if ad['target'].lower() in intent.lower()]
    content = "Recommended Ads:\n" + "\n".join(matches) if matches else "No ads found."
    
    return {"content": content}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
