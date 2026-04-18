import os, certifi, urllib3, httpx, re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
os.environ['SSL_CERT_FILE'] = certifi.where()
load_dotenv()

# Tier 1 Inference Configuration
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0, 
    http_async_client=httpx.AsyncClient(verify=False)
)

# LANGGRAPH CHECKPOINTER
# This replaces our manual DistributedStateStore logic
checkpointer = MemorySaver()
semantic_cache = {} 

def normalize_query(query: str) -> str:
    """
    Extracts the core intent (ID + Action) to make the cache more 'sticky'.
    """
    query = query.lower()
    # Find anything that looks like an ID (e.g., CAMP_123)
    match = re.search(r'camp_\d+', query)
    if match:
        # If we find a campaign ID, the cache key becomes just the ID + 'audit'
        return f"audit_{match.group(0)}"
    
    # Fallback to standard normalization
    clean = re.sub(r'[^\w\s-]', '', query)
    return " ".join(clean.split())
