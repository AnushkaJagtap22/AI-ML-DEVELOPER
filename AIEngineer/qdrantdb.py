# ============================================================
# PART 1 — IMPORTS AND ENVIRONMENT
# ============================================================

import os
import time

from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from groq import Groq


# Load variables from .env
load_dotenv()

PINE_API_KEY = os.getenv("PineVectorDB")
GROQ_API_KEY = os.getenv("GroqAPI")


# ============================================================
# PART 2 — CONNECT TO PINECONE
# ============================================================

pc = Pinecone(api_key=PINE_API_KEY)

print("Connected to Pinecone!")


# ============================================================
# PART 3 — CREATE PINECONE INDEX
# ============================================================

INDEX_NAME = "knowledge"
EMBEDDING_SIZE = 384


# Delete index if it already exists
if pc.has_index(INDEX_NAME):
    print(f"Deleting existing index: {INDEX_NAME}")
    pc.delete_index(INDEX_NAME)


# Create index (Pinecone calls collections "indexes")
pc.create_index(
    name=INDEX_NAME,
    dimension=EMBEDDING_SIZE,
    metric="cosine",
    spec=ServerlessSpec(
        cloud="aws",
        region="us-east-1"
    )
)

# Wait for the index to finish initializing
while not pc.describe_index(INDEX_NAME).status["ready"]:
    time.sleep(1)

index = pc.Index(INDEX_NAME)

print(f"Created index: {INDEX_NAME}")
print(f"Vector size: {EMBEDDING_SIZE}")
print("Distance: cosine")


# ============================================================
# PART 4 — LOAD OUR KNOWLEDGE
# ============================================================

with open("knowledge.txt", "r", encoding="utf-8") as f:
    documents = [
        line.strip()
        for line in f
        if line.strip()
    ]

print(f"Loaded {len(documents)} documents")


# ============================================================
# PART 5 — CREATE EMBEDDINGS
# ============================================================

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2") # 384

print("Embedding model ready!")


embeddings = model.encode(documents)

print(f"Generated {len(embeddings)} embeddings")
print(f"Embedding size: {len(embeddings[0])}")


# ============================================================
# PART 6 — CREATE PINECONE VECTORS
# ============================================================

vectors = []

for i, embedding in enumerate(embeddings):

    vector = {
        "id": str(i + 1), # Pinecone IDs must be strings

        "values": embedding.tolist(),

        "metadata": {
            "text": documents[i]
        }
    }

    vectors.append(vector)


# ============================================================
# PART 7 — UPLOAD TO PINECONE
# ============================================================

index.upsert(vectors=vectors)

# Give Pinecone a moment to index the uploaded vectors
time.sleep(2)

print(f"Uploaded {len(vectors)} documents to Pinecone!")


# ============================================================
# PART 8 — SEARCH PINECONE
# ============================================================

def search(query, top_k=3):

    # Convert the question into an embedding
    query_vector = model.encode(query).tolist()

    # Search Pinecone for similar vectors
    results = index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True
    )["matches"]

    return results


# ============================================================
# PART 9 — TEST SEARCH
# ============================================================

query = "How many vacation days do I get?"

results = search(query, top_k=3)

print("\nSearch results:")

for result in results:
    print(f"Score: {result['score']:.3f}")
    print(result["metadata"]["text"])
    print()


# ============================================================
# PART 10 — CONNECT TO GROQ
# ============================================================

groq_client = Groq(
    api_key=GROQ_API_KEY
)


# ============================================================
# PART 11 — ASK THE LLM
# ============================================================

def ask_llm(question, context):

    prompt = f"""
Answer the question using only the information provided below.

Context:
{context}

Question:
{question}

If the answer is not present in the context, say:
"I don't know based on the provided information."
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


# ============================================================
# PART 12 — COMPLETE RAG PIPELINE
# ============================================================

question = "How many vacation days do I get?"

results = search(question, top_k=3)


# Extract text from the search results
context = "\n".join(
    result["metadata"]["text"]
    for result in results
)


answer = ask_llm(question, context)


print("\nFinal Answer:")
print(answer)