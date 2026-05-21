from app.core.config import settings


class MemoryStore:
    def __init__(self) -> None:
        self._collection = None

    @property
    def collection(self):
        if self._collection is None:
            import chromadb

            client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
            self._collection = client.get_or_create_collection("agent_memory")
        return self._collection

    def remember(self, agent_id: str, text: str) -> dict:
        doc_id = f"{agent_id}:{abs(hash(text))}"
        self.collection.upsert(ids=[doc_id], documents=[text], metadatas=[{"agent_id": agent_id}])
        return {"id": doc_id, "stored": True}

    def recall(self, agent_id: str, query: str, limit: int = 5) -> dict:
        results = self.collection.query(query_texts=[query], n_results=limit, where={"agent_id": agent_id})
        return {"matches": results.get("documents", [[]])[0]}


memory_store = MemoryStore()
