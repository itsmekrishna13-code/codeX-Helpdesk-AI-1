"""Ensure ingest/db_insert never write zero-vector placeholders."""
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))


def test_ingest_insert_chunk_source_has_no_zero_placeholder():
    path = os.path.join(ROOT, 'scripts', 'ingest_kb.py')
    src = open(path, encoding='utf-8').read()
    assert '[0.0] * 768' not in src
    assert '_embed_text' in src


def test_db_insert_insert_chunk_source_has_no_zero_placeholder():
    path = os.path.join(ROOT, 'scripts', 'db_insert.py')
    src = open(path, encoding='utf-8').read()
    assert '[0.0] * 768' not in src
    assert '_embed_text' in src


def test_reembed_script_uses_retrieval_document():
    path = os.path.join(ROOT, 'scripts', 'reembed_chunks.py')
    src = open(path, encoding='utf-8').read()
    assert 'RETRIEVAL_DOCUMENT' in src
    assert 'outputDimensionality' in src
    assert '768' in src
