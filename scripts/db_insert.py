"""db_insert.py — Insert documents + chunks into Supabase via REST API.

Strategy:
1. Insert documents (one per clean text file) → get back auto-generated IDs
2. Chunk each file (500 chars, 50 overlap) → insert chunks with valid document_id
3. Embedding: placeholder [0.0]*768 (NOT NULL constraint satisfied)
4. Omit 'id' → auto-generate (GENERATED ALWAYS IDENTITY constraint satisfied)
"""

import os
import sys
import httpx
from dotenv import load_dotenv

load_dotenv(r"D:\Srujan hackathon\codeX\backend\.env")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")

headers = {
    "apikey": SUPABASE_KEY,
    "Authorization": "Bearer " + SUPABASE_KEY,
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}

DATA_DIR = r"D:\Srujan hackathon\codeX\backend\data\clean"

# Category mapping from filename to category
def get_category(filename: str) -> str:
    name = filename.lower()
    if "fee" in name:
        return "fees"
    elif "admission" in name or "admit" in name:
        return "admission"
    elif "exam" in name or "result" in name:
        return "exam"
    elif "dept" in name:
        return "departments"
    elif "notice" in name or "event" in name:
        return "notices"
    elif "scholarship" in name:
        return "scholarships"
    elif "placement" in name:
        return "placement"
    elif "student" in name or "rule" in name:
        return "rules"
    elif "academic" in name or "calendar" in name:
        return "calendar"
    elif "about" in name:
        return "about"
    else:
        return "general"


def chunk_text(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    """Chunk text into overlapping chunks."""
    if len(text) <= size:
        return [text] if text.strip() else []
    
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += size - overlap
    
    return chunks


def insert_document(title: str, category: str) -> int | None:
    """Insert one document and return its auto-generated ID."""
    body = {
        "title": title,
        "source_link": "college-website",
        "category": category,
        "version": 1,
    }
    
    resp = httpx.post(
        SUPABASE_URL + "/rest/v1/documents",
        headers=headers,
        json=body,
        timeout=15,
    )
    
    if resp.status_code == 201:
        data = resp.json()
        if isinstance(data, list) and data:
            return data[0].get("id")
        elif isinstance(data, dict):
            return data.get("id")
    
    print("  Insert doc error:", resp.status_code, resp.text[:150])
    return None


def insert_chunk(document_id: int, content: str, category: str) -> bool:
    """Insert one chunk with a REAL embedding (never a zero placeholder)."""
    embedding = _embed_text(content)
    if not embedding:
        print("  skip chunk: embedding unavailable (no zero placeholder written)")
        return False
    body = {
        "document_id": document_id,
        "content": content,
        "embedding": embedding,
        "language": "en",
        "category": category,
    }

    resp = httpx.post(
        SUPABASE_URL + "/rest/v1/chunks",
        headers=headers,
        json=body,
        timeout=15,
    )

    return resp.status_code == 201


def _embed_text(text: str) -> list[float]:
    import os
    import httpx
    key = os.environ.get("GEMINI_API_KEY", "")
    base = (os.environ.get("GEMINI_EMBED_URL")
            or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
    model = os.environ.get("GEMINI_EMBED_MODEL", "gemini-embedding-001")
    if not key or not text:
        return []
    try:
        resp = httpx.post(
            base + "/models/" + model + ":embedContent",
            json={"model": "models/" + model,
                  "content": {"parts": [{"text": text}]},
                  "taskType": "RETRIEVAL_DOCUMENT",
                  "outputDimensionality": 768},
            headers={"x-goog-api-key": key},
            timeout=30,
        )
        if resp.status_code != 200:
            return []
        raw = resp.json().get("embedding")
        vals = raw.get("values") if isinstance(raw, dict) else raw
        if isinstance(vals, list) and len(vals) == 768:
            return vals
    except Exception:
        return []
    return []


def main():
    print("Starting DB insert...")
    print("Supabase:", SUPABASE_URL)
    print("Data dir:", DATA_DIR)
    print()
    
    # Get all .txt files
    files = [f for f in os.listdir(DATA_DIR) if f.endswith(".txt")]
    print(f"Found {len(files)} files")
    print()
    
    total_docs = 0
    total_chunks = 0
    errors = []
    
    for filename in sorted(files):
        filepath = os.path.join(DATA_DIR, filename)
        
        # Read file
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception as e:
            print(f"  Read error {filename}: {e}")
            errors.append(filename)
            continue
        
        if not text.strip():
            print(f"  Empty file: {filename}")
            continue
        
        # Determine category
        category = get_category(filename)
        title = filename.replace(".txt", "").replace("-", " ").title()
        
        # Step 1: Insert document
        doc_id = insert_document(title, category)
        if doc_id is None:
            print(f"  FAILED doc: {filename}")
            errors.append(filename)
            continue
        
        total_docs += 1
        
        # Step 2: Chunk and insert
        chunks = chunk_text(text, size=500, overlap=50)
        doc_chunks_ok = 0
        for chunk_text_content in chunks:
            if insert_chunk(doc_id, chunk_text_content, category):
                doc_chunks_ok += 1
                total_chunks += 1
            else:
                errors.append(filename + " chunk")
        
        print(f"  OK {filename}: doc_id={doc_id}, {doc_chunks_ok}/{len(chunks)} chunks, cat={category}")
    
    print()
    print("=" * 50)
    print(f"COMPLETE: {total_docs} documents, {total_chunks} chunks inserted")
    if errors:
        print(f"ERRORS ({len(errors)}): {errors[:5]}...")
    
    # Verify counts
    print()
    print("Verifying...")
    for table in ["documents", "chunks"]:
        resp = httpx.get(
            SUPABASE_URL + f"/rest/v1/{table}?select=count",
            headers=headers,
            timeout=10,
        )
        if resp.status_code == 200:
            count = resp.json()[0].get("count", 0)
            print(f"  {table}: {count} rows")


if __name__ == "__main__":
    main()
