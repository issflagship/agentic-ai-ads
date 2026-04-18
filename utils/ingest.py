import os
import ssl
import warnings
import urllib3
import certifi
from pinecone import Pinecone
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

# --- CORPORATE BYPASS ---
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context
os.environ['CURL_CA_BUNDLE'] = ""
os.environ['PYTHONHTTPSVERIFY'] = "0"

load_dotenv()

def main():
    print("\n--- 🔎 DEBUG START ---")
    
    # 1. Check File Path
    # Ensure this points to where your ad_policies.md actually sits
    # If you are running from the root, 'services/data/ad_policies.md' is correct.
    policy_path = os.path.join("services", "data", "ad_policies.md")
    print(f"Checking for file at: {os.path.abspath(policy_path)}")
    
    if not os.path.exists(policy_path):
        print(f"❌ ERROR: File not found! Current directory: {os.getcwd()}")
        return
    
    with open(policy_path, "r") as f:
        text = f.read()
    
    if not text.strip():
        print("❌ ERROR: File is empty! Add some policy text to ad_policies.md.")
        return
    print(f"✅ Successfully read file ({len(text)} characters).")

    # 2. Chunking
    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=20)
    chunks = splitter.split_text(text)
    print(f"✅ Created {len(chunks)} chunks.")

    # 3. Embedding
    print("🧠 Loading embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    vectors = []
    for i, chunk in enumerate(chunks):
        vec = embeddings.embed_query(chunk)
        vectors.append({"id": f"p-{i}", "values": vec, "metadata": {"text": chunk}})
    print(f"✅ Generated {len(vectors)} embedding vectors.")

    # 4. Pinecone Upsert
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index_name = os.getenv("PINECONE_INDEX")
    index = pc.Index(index_name)
    
    print(f"📤 Upserting to Pinecone index: {index_name}...")
    try:
        upsert_response = index.upsert(vectors=vectors)
        print(f"✅ Pinecone Response: {upsert_response}")
        print("\n🎉 INGESTION COMPLETE. Wait ~10 seconds for Pinecone to index...")
    except Exception as e:
        print(f"❌ UPSERT FAILED: {e}")

if __name__ == "__main__":
    main()
