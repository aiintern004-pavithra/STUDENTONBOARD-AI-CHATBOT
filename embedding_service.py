
import requests

from config.settings import (
    OLLAMA_URL,
    EMBEDDING_MODEL,
    VECTOR_SIZE
)


class EmbeddingService:
    """Generate and validate text embeddings using Ollama."""

    def __init__(self):
        self.url = f"{OLLAMA_URL}/api/embed"
        self.model = EMBEDDING_MODEL

    def generate_embedding(self, text: str) -> list[float]:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Input text cannot be empty.")

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "input": text.strip()
                },
                timeout=60
            )

            response.raise_for_status()
            data = response.json()

            embeddings = data.get("embeddings")

            if not embeddings or not embeddings[0]:
                raise RuntimeError(
                    "Ollama returned an empty embedding."
                )

            vector = embeddings[0]

            if len(vector) != VECTOR_SIZE:
                raise ValueError(
                    f"Expected {VECTOR_SIZE} dimensions, "
                    f"received {len(vector)}."
                )

            return vector

        except requests.RequestException as exc:
            raise RuntimeError(
                f"Embedding service connection failed: {exc}"
            ) from exc

    def check_model(self) -> bool:
        response = requests.get(
            f"{OLLAMA_URL}/api/tags",
            timeout=10
        )
        response.raise_for_status()

        models = response.json().get("models", [])

        return any(
            model.get("name") == self.model
            or model.get("name", "").startswith(
                self.model.split(":")[0] + ":"
            )
            for model in models
        )
