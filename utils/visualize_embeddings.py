import matplotlib.pyplot as plt
from sklearn.manifold import TSNE
import numpy as np
from langchain_huggingface import HuggingFaceEmbeddings

# 1. Setup the Embedding Model
model_name = "sentence-transformers/all-MiniLM-L6-v2"
embeddings_model = HuggingFaceEmbeddings(model_name=model_name)

# 2. Sample Data: Messy Campaign Notes
campaign_notes = [
    "ROAS is 1.2, which is critically low for CAMP_123",
    "Performance is struggling, ROAS below 1.5 threshold",
    "CAMP_456 is healthy with a ROAS of 2.5",
    "Strong performance on CAMP_456, exceeding all targets",
    "Budget for CAMP_999 is $50,000",
    "High spend detected on brand campaign CAMP_999",
    "User query: Which campaigns are failing?"
]

# 3. Generate Vectors
vectors = np.array(embeddings_model.embed_documents(campaign_notes))

# 4. Compress 384 dimensions into 2D using t-SNE
tsne = TSNE(n_components=2, perplexity=2, random_state=42)
reduced_vectors = tsne.fit_transform(vectors)

# 5. Plot the results
plt.figure(figsize=(10, 7))
for i, note in enumerate(campaign_notes):
    x, y = reduced_vectors[i]
    plt.scatter(x, y)
    plt.text(x + 0.1, y + 0.1, note[:30] + "...", fontsize=9)

plt.title("Semantic Map of AdTech Campaign Data")
plt.xlabel("Semantic Dimension 1")
plt.ylabel("Semantic Dimension 2")
plt.grid(True, alpha=0.3)
plt.show()
