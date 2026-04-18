import truststore
truststore.inject_into_ssl()

import os
from pinecone import Pinecone

# 1. Connect to your index
pc = Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))
index = pc.Index("adtech-policies-local")

# 2. Delete all vectors in the default namespace
print("Cleaning up index...")
index.delete(delete_all=True)

# 3. Verify
stats = index.describe_index_stats()
print(f"Cleanup complete. Total vectors now: {stats['total_vector_count']}")
