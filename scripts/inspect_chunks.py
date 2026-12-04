from pathlib import Path

from src.indexing.python_chunker import chunk_python


file_path = Path("data/raw/vllm-0.10.1/setup.py")
content = file_path.read_text(encoding="utf-8")

chunks = chunk_python(content, str(file_path), char_limit=500)

for i, chunk in enumerate(chunks, 1):
    print(f"\n--- CHUNK {i} ({len(chunk.text)} caracteres) ---")
    print(chunk.text)