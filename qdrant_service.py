
import requests

from config.settings import (
    QDRANT_URL,
    QDRANT_COLLECTION,
    VECTOR_SIZE
)


class QdrantService:
    """Connect to Qdrant using its HTTP REST API."""

    def __init__(self):
        self.base_url = QDRANT_URL.rstrip("/")
        self.collection = QDRANT_COLLECTION

    def check_connection(self):
        response = requests.get(
            f"{self.base_url}/collections",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    def collection_exists(self):
        data = self.check_connection()

        collections = data.get("result", {}).get(
            "collections", []
        )

        return any(
            item.get("name") == self.collection
            for item in collections
        )

    def ensure_collection(self):
        if not self.collection_exists():
            response = requests.put(
                f"{self.base_url}/collections/{self.collection}",
                json={
                    "vectors": {
                        "size": VECTOR_SIZE,
                        "distance": "Cosine"
                    }
                },
                timeout=15
            )
            response.raise_for_status()

        return self.collection

    def get_collection_info(self):
        response = requests.get(
            f"{self.base_url}/collections/{self.collection}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
