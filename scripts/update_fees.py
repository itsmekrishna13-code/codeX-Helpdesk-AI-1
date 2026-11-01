"""update_fees.py — Delete old garbage fees chunks + insert real OCR fees data."""

import os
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

FEES_FILE = r"D:\Srujan hackathon\codeX\backend\data\clean\fees-structure-ocr.txt"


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


def main():
    print("Step 1: Delete old fees chunks...")
    
    # Delete ALL old fees chunks
    r = httpx.delete(
        SUPABASE_URL + "/rest/v1/chunks?category=eq.fees",
        headers=headers,
        timeout=15,
    )
    print(f"  Delete status: {r.status_code}")
    
    # Verify deletion
    r2 = httpx.get(
        SUPABASE_URL + "/rest/v1/chunks?select=count&category=eq.fees",
        headers=headers,
        timeout=10,
    )
    remaining = r2.json()[0].get("count", 0)
    print(f"  Remaining fees chunks: {remaining}")
    
    if remaining > 0:
        print("  WARNING: Some chunks remain, trying force delete...")
        r3 = httpx.delete(
            SUPABASE_URL + "/rest/v1/chunks?category=eq.fees",
            headers=headers,
            timeout=15,
        )
        print(f"  Force delete: {r3.status_code}")
    
    print()
    print("Step 2: Read new fees data...")
    
    with open(FEES_FILE, "r", encoding="utf-8") as f:
        text = f.read()
    
    print(f"  File size: {len(text):,} chars")
    
    # Find document_id for fees category
    r4 = httpx.get(
        SUPABASE_URL + "/rest/v1/documents?select=id,title&category=eq.fees",
        headers=headers,
        timeout=10,
    )
    docs = r4.json()
    if not docs:
        print("  ERROR: No fees document found!")
        return
    
    doc_id = docs[0]["id"]
    print(f"  Found fees document: id={doc_id}, title={docs[0]['title']}")
    
    print()
    print("Step 3: Chunk and insert...")
    
    chunks = chunk_text(text, size=500, overlap=50)
    print(f"  Total chunks: {len(chunks)}")
    
    inserted = 0
    for i, chunk_content in enumerate(chunks):
        body = {
            "document_id": doc_id,
            "content": chunk_content,
            "embedding": [0.0] * 768,
            "language": "en",
            "category": "fees",
        }
        
        r5 = httpx.post(
            SUPABASE_URL + "/rest/v1/chunks",
            headers=headers,
            json=body,
            timeout=15,
        )
        
        if r5.status_code == 201:
            inserted += 1
        else:
            print(f"  ERROR chunk {i}: {r5.status_code} {r5.text[:100]}")
        
        if (i + 1) % 10 == 0:
            print(f"  Progress: {i + 1}/{len(chunks)} chunks...")
    
    print()
    print("=" * 50)
    print(f"COMPLETE: {inserted}/{len(chunks)} fees chunks inserted")
    
    # Final verify
    r6 = httpx.get(
        SUPABASE_URL + "/rest/v1/chunks?select=count&category=eq.fees",
        headers=headers,
        timeout=10,
    )
    final_count = r6.json()[0].get("count", 0)
    print(f"Final fees chunks in DB: {final_count}")


if __name__ == "__main__":
    main()
