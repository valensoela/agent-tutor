import os
from datetime import datetime
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

# ENV
load_dotenv()

# VECTOR STORE
vector_db = Chroma(
    persist_directory=os.getenv("CHROMA_PATH"),
    embedding_function=OpenAIEmbeddings(),
    collection_name="tutor_chroma",
)


# ADD NEW REGISTER
def add_memory(text: str, user_id: str, metadata_type: str = "fact"):
    date = datetime.now().strftime("%d/%m/%Y")

    vector_db.add_texts(
        texts=[text],
        metadatas=[{"user_id": user_id, "type": metadata_type, "date": date}],
    )


# SEARCH REGISTERS BY QUERY
def search_memory(query: str, user_id: str, k: int = 10) -> list:
    results = vector_db.similarity_search(query=query, k=k, filter={"user_id": user_id})

    return results


# SEARCH REGISTERS BY USER
def get_all_user_memories(user_id: str) -> list:
    results = vector_db.get(where={"user_id": user_id})
    all_memories = [
        {"content": doc, "metadata": meta}
        for doc, meta in zip(results["documents"], results["metadatas"])
    ]

    return all_memories
