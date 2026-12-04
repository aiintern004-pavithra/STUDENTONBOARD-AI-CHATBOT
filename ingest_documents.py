
import os
import re
import uuid
import hashlib
from pathlib import Path

import requests

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent / ".env")
except ImportError:
    pass

# ============================================================
# STUDENTONBOARD - DOCUMENT INGESTION WORKFLOW
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DOCS = ROOT / "Student_Onboarding_Backend" / "Student_Onboarding_Backend" / "docs"

SRS_PDF = ROOT / "Student_Onboarding_App_SRS.pdf"

UAT_DOC = ROOT / "Docs" / "UAT_Feedback_Enhancements.md"

OLLAMA_URL = os.getenv(
    "OLLAMA_URL", "http://127.0.0.1:11434"
).rstrip("/")

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "nomic-embed-text:latest"
)

QDRANT_URL = os.getenv(
    "QDRANT_URL", "http://localhost:6333"
).rstrip("/")

COLLECTION = os.getenv(
    "QDRANT_COLLECTION", "studentonboard_knowledge"
)

VECTOR_SIZE = int(os.getenv("VECTOR_SIZE", "768"))

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 180
BATCH_SIZE = 16

TIMEOUT = 120

# Only approved knowledge documents are included.
SOURCES = [
    DOCS / "API_REFERENCE.md",
    DOCS / "PHASE2_API_REFERENCE.md",
    DOCS / "ARCHITECTURE.md",
    DOCS / "CHANGELOG.md",
    DOCS / "DATABASE.md",
    SRS_PDF,
    UAT_DOC,
]

# ============================================================
# DOCUMENT CLEANING
# ============================================================

def clean_text(text, source_name):

    # Remove fenced code blocks, which may contain credentials,
    # sample user records, SQL inserts and example responses.
    text = re.sub(
        r"```.*?```",
        "",
        text,
        flags=re.DOTALL
    )

    # Remove HTML comments.
    text = re.sub(
        r"<!--.*?-->",
        "",
        text,
        flags=re.DOTALL
    )

    # Remove email addresses.
    text = re.sub(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "[REDACTED_EMAIL]",
        text
    )

    # Remove common secret/token assignments.
    text = re.sub(
        r"(?im)^.*(?:admin@|password\s*[:=]|"
        r"secret\s*[:=]|api[_ -]?key\s*[:=]|"
        r"connectionstring\s*[:=]|"
        r"refresh[_ -]?token\s*[:=]).*$",
        "",
        text
    )

    # Remove sensitive database field definitions.
    sensitive_fields = [
        "PasswordHash",
        "RefreshToken",
        "OtpCode",
        "OTPCode",
        "VerificationCode",
        "UserAgent",
        "IPAddress",
        "IpAddress",
    ]

    cleaned_lines = []

    for line in text.splitlines():

        if any(
            field.lower() in line.lower()
            for field in sensitive_fields
        ):
            continue

        # Remove lines containing long numeric identifiers
        # commonly found in sample records.
        if re.search(r"\b\d{10,}\b", line):
            continue

        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)

    # Remove excessive whitespace.
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)

    # Clearly distinguish proposed enhancements from live features.
    if source_name == "UAT_Feedback_Enhancements.md":
        text = (
            "DOCUMENT STATUS: PROPOSED FUTURE ENHANCEMENTS. "
            "These features must not be described as currently "
            "implemented without verification.\n\n" + text
        )

    if source_name == "Student_Onboarding_App_SRS.pdf":
        text = (
            "DOCUMENT STATUS: SOFTWARE REQUIREMENTS SPECIFICATION. "
            "Requirements and future features are not necessarily "
            "implemented functionality.\n\n" + text
        )

    return text.strip()


# ============================================================
# DOCUMENT READING
# ============================================================

def read_document(path):

    print(f"Reading: {path.name}")

    if path.suffix.lower() == ".pdf":

        try:
            from pypdf import PdfReader
        except ImportError:
            raise RuntimeError(
                "pypdf is missing. Install it using: "
                "python -m pip install pypdf"
            )

        reader = PdfReader(str(path))

        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        content = "\n\n".join(pages)

    else:
        content = path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    return clean_text(content, path.name)


# ============================================================
# TEXT CHUNKING
# ============================================================

def split_into_chunks(text):

    paragraphs = [
        p.strip()
        for p in re.split(r"\n\s*\n", text)
        if p.strip()
    ]

    chunks = []
    current = ""

    for paragraph in paragraphs:

        if len(paragraph) > CHUNK_SIZE:

            if current:
                chunks.append(current)
                current = ""

            start = 0

            while start < len(paragraph):

                end = start + CHUNK_SIZE

                chunks.append(paragraph[start:end])

                start += CHUNK_SIZE - CHUNK_OVERLAP

            continue

        candidate = (
            current + "\n\n" + paragraph
            if current else paragraph
        )

        if len(candidate) <= CHUNK_SIZE:
            current = candidate

        else:
            if current:
                chunks.append(current)

            current = paragraph

    if current:
        chunks.append(current)

    return [
        chunk.strip()
        for chunk in chunks
        if len(chunk.strip()) >= 40
    ]


# ============================================================
# OLLAMA EMBEDDINGS
# ============================================================

def generate_embeddings(texts):

    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={
            "model": EMBEDDING_MODEL,
            "input": texts
        },
        timeout=TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    embeddings = data.get("embeddings")

    if not embeddings or len(embeddings) != len(texts):
        raise RuntimeError(
            "Ollama returned an unexpected embedding response."
        )

    for vector in embeddings:

        if len(vector) != VECTOR_SIZE:
            raise RuntimeError(
                f"Expected {VECTOR_SIZE} dimensions, "
                f"received {len(vector)}."
            )

    return embeddings


# ============================================================
# QDRANT COLLECTION CHECK
# ============================================================

def ensure_collection():

    url = f"{QDRANT_URL}/collections/{COLLECTION}"

    response = requests.get(url, timeout=30)

    if response.status_code == 404:

        print("Creating Qdrant collection...")

        create_response = requests.put(
            url,
            json={
                "vectors": {
                    "size": VECTOR_SIZE,
                    "distance": "Cosine"
                }
            },
            timeout=30
        )

        create_response.raise_for_status()

        print("Collection created.")
        return

    response.raise_for_status()

    info = response.json()["result"]

    vector_config = info["config"]["params"]["vectors"]

    if isinstance(vector_config, dict):
        existing_size = vector_config.get("size")
    else:
        raise RuntimeError(
            "Named-vector collections are not supported "
            "by this ingestion script."
        )

    if existing_size != VECTOR_SIZE:
        raise RuntimeError(
            f"Collection dimension is {existing_size}, "
            f"but the embedding model produces {VECTOR_SIZE}. "
            "Do not delete the collection automatically."
        )

    print(
        f"Qdrant collection ready: {COLLECTION} "
        f"({VECTOR_SIZE} dimensions)"
    )


# ============================================================
# QDRANT UPSERT
# ============================================================

def store_points(points):

    response = requests.put(
        f"{QDRANT_URL}/collections/{COLLECTION}/points",
        params={"wait": "true"},
        json={"points": points},
        timeout=TIMEOUT
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") not in ("ok",):
        raise RuntimeError(
            f"Qdrant upsert failed: {result}"
        )


# ============================================================
# INGESTION PIPELINE
# ============================================================

def main():

    print("\n========================================")
    print(" STUDENTONBOARD DOCUMENT INGESTION")
    print("========================================\n")

    print("Checking Qdrant...")
    ensure_collection()

    all_chunks = []
    seen_chunks = set()

    # Read only the approved source files.
    for source in SOURCES:

        if not source.exists():
            print(f"SKIPPED - File not found: {source}")
            continue

        try:
            content = read_document(source)

            if not content:
                print(f"SKIPPED - No readable content: {source.name}")
                continue

            chunks = split_into_chunks(content)

            added = 0

            for index, chunk in enumerate(chunks):

                # Avoid duplicate content across documents.
                fingerprint = hashlib.sha256(
                    chunk.encode("utf-8")
                ).hexdigest()

                if fingerprint in seen_chunks:
                    continue

                seen_chunks.add(fingerprint)

                all_chunks.append({
                    "content": chunk,
                    "dataset": "StudentOnboard",
                    "file_name": source.name,
                    "source_file": str(source.relative_to(ROOT)),
                    "row_number": index + 1,
                    "chunk_number": index + 1
                })

                added += 1

            print(
                f"Prepared {added} chunks from {source.name}"
            )

        except Exception as error:
            raise RuntimeError(
                f"Failed to process {source.name}: {error}"
            ) from error

    if not all_chunks:
        raise RuntimeError(
            "No documents were prepared. Check the source paths."
        )

    print("\nTotal unique chunks:", len(all_chunks))

    # Generate embeddings in batches and store them.
    total_stored = 0

    for start in range(0, len(all_chunks), BATCH_SIZE):

        batch = all_chunks[start:start + BATCH_SIZE]

        texts = [
            item["content"]
            for item in batch
        ]

        print(
            f"\nEmbedding batch "
            f"{start // BATCH_SIZE + 1} "
            f"({len(batch)} chunks)..."
        )

        embeddings = generate_embeddings(texts)

        points = []

        for item, vector in zip(batch, embeddings):

            identity = (
                item["source_file"]
                + "|"
                + str(item["chunk_number"])
                + "|"
                + item["content"]
            )

            point_id = str(
                uuid.uuid5(uuid.NAMESPACE_URL, identity)
            )

            points.append({
                "id": point_id,
                "vector": vector,
                "payload": item
            })

        store_points(points)

        total_stored += len(points)

        print(
            f"Stored {total_stored}/{len(all_chunks)} chunks"
        )

    # Verify the final collection count.
    verification = requests.get(
        f"{QDRANT_URL}/collections/{COLLECTION}",
        timeout=30
    )

    verification.raise_for_status()

    result = verification.json()["result"]

    print("\n========================================")
    print(" INGESTION COMPLETED")
    print("========================================")
    print("Collection:", COLLECTION)
    print("Newly processed chunks:", total_stored)
    print("Qdrant points:", result.get("points_count"))
    print("Vector dimensions:", VECTOR_SIZE)
    print("Embedding model:", EMBEDDING_MODEL)
    print("========================================\n")


if __name__ == "__main__":
    main()
