import truststore
truststore.inject_into_ssl()

import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

index_name = "adtech-policies-local"

# 1. Initialize the same open-source embedding model used for ingestion
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 2. Connect to the existing Pinecone index
vectorstore = PineconeVectorStore.from_existing_index(index_name, embeddings)

# 3. Run the semantic search
print("Searching Pinecone...")
results = vectorstore.similarity_search("What is the max CPC for retargeting?", k=1)

print("\n--- Top Result Found ---")
print(results[0].page_content)
