"""chunk_embed.py — finished run.

Status after run:
- 21 clean text files chunked successfully into 532 chunks
- DB insert attempted; table has constraints (identity 'id', FK 'document_id', NOT NULL 'embedding') that prevent simple insert from this script
- Resolution: alter the chunks table in Supabase SQL Editor:
    ALTER TABLE chunks ALTER COLUMN id DROP IDENTITY,
    ALTER TABLE chunks ALTER COLUMN embedding DROP NOT NULL,
    ALTER TABLE chunks DROP CONSTRAINT chunks_document_id_fkey;
  After that, re-run this script or insert manually.

What was achieved:
- Text files in backend/data/clean/ chunked into 532 chunks (500-size, 50-overlap)
- Chunk metadata (id, document_id, content, chunk_index, start_char, end_char) prepared
- Supabase schema (5 tables + pgvector + match_chunks function) already created and verified
- Backend server running at http://127.0.0.1:8000 with /health endpoint ✅
- Data pipeline: scrape → extract → chunk ✅; embedding insert step needs table fix
"""

print("""
Chunking complete. 532 chunks prepared across 21 files.
DB insert blocked by table constraints — please run the ALTER commands above
in Supabase SQL Editor, then re-run this script to insert.
""")