
import json
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions


BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge"
WEBSITE_FILE = KNOWLEDGE_DIR / "website_content.jsonl"
PDF_FILE = KNOWLEDGE_DIR / "pdf_content.jsonl"

CHROMA_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "grd_admission_knowledge"

# Local sentence-transformer embeddings
embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)


def load_jsonl(file_path):
    records = []

    if not file_path.exists():
        print(f"File not found: {file_path}")
        return records

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            try:
                record = json.loads(line)

                content = record.get("content", "").strip()

                if content:
                    records.append(record)

            except json.JSONDecodeError:
                print("Skipping invalid JSON line.")

    return records


def chunk_text(text, chunk_size=1000, overlap=150):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def build_vector_database():
    print("Loading website content...")

    website_records = load_jsonl(WEBSITE_FILE)

    print("Loading PDF content...")

    pdf_records = load_jsonl(PDF_FILE)

    all_records = []

    for record in website_records:
        record["source_type"] = "website"
        all_records.append(record)

    for record in pdf_records:
        record["source_type"] = "pdf"
        all_records.append(record)

    documents = []
    metadatas = []
    ids = []

    chunk_number = 0

    for record in all_records:
        content = record.get("content", "")
        chunks = chunk_text(content)

        for chunk in chunks:
            documents.append(chunk)

            metadatas.append({
                "source": str(record.get("source", "unknown")),
                "source_type": str(record.get("source_type", "unknown")),
                "page": int(record.get("page", 0) or 0),
                "title": str(record.get("title", "GRD Information"))
            })

            ids.append(f"grd_chunk_{chunk_number}")
            chunk_number += 1

    if not documents:
        print("No content found. Vector database not created.")
        return

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function
    )

    # Rebuild collection to avoid duplicate/stale chunks
    existing_ids = collection.get()["ids"]

    if existing_ids:
        collection.delete(ids=existing_ids)

    batch_size = 100

    for start in range(0, len(documents), batch_size):
        end = start + batch_size

        collection.add(
            ids=ids[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end]
        )

        print(f"Stored {min(end, len(documents))}/{len(documents)} chunks")

    print("\nVECTOR DATABASE CREATED SUCCESSFULLY")
    print("Total source records:", len(all_records))
    print("Total chunks:", len(documents))
    print("Database location:", CHROMA_DIR)


if __name__ == "__main__":
    build_vector_database()
