import os, ssl, certifi, urllib3
from fastapi import FastAPI
from pydantic import BaseModel
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

# --- CORPORATE SSL BYPASS ---
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context

load_dotenv()
app = FastAPI(title="Policy-Vector-Expert")

class ToolArguments(BaseModel):
    arguments: dict

# Initialize Pinecone
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("PINECONE_INDEX"))
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

@app.post("/tools/query_compliance_policy/call")
async def query_policy(args: ToolArguments):
    topic = args.arguments.get("topic", "")
    print(f"🕵️ Policy Tool: Vector search for: '{topic}'")
    
    query_vec = embeddings.embed_query(topic)
    results = index.query(vector=query_vec, top_k=2, include_metadata=True)
    
    content = "\n---\n".join([m['metadata']['text'] for m in results['matches']]) if results['matches'] else "No policy found."
    return {"content": content}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
