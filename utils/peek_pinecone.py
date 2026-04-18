import truststore
truststore.inject_into_ssl()

import os
from pinecone import Pinecone

# 1. Setup connection
pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("adtech-policies-local")

# 2. Get high-level stats (How many vectors do we have?)
stats = index.describe_index_stats()
print(f"Index Stats: {stats}\n")

# 3. "Peek" at data
# We send a dummy vector of 384 zeros to find the top 2 matches
dummy_vector = [0.0] * 384 

results = index.query(
    vector=dummy_vector, 
    top_k=2, 
    include_values=True,   # This shows the 384-float math
    include_metadata=True  # This shows the original text
)

print("--- Pinecone Data Dump ---")
for match in results['matches']:
    print(f"\n[ID]: {match['id']}")
    print(f"[Score]: {match['score']}") # Similarity to our dummy vector
    print(f"[Text Snippet]: {match['metadata']['text'][:100]}...") 
    print(f"[First 5 Vector Values]: {match['values'][:5]}")
