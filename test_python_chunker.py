from src.indexing.python_chunker import chunk_python


def test_chunk_python_preserves_content():
    content = """import os


def hello():
    print("Hello")


class Example:
    def method(self):
        pass
"""

    chunks = chunk_python(content, "example.py")

    assert "".join(chunk.text for chunk in chunks) == content


def test_chunk_python_respects_char_limit():
    content = "x = 1\n" * 1000

    chunks = chunk_python(
        content,
        "example.py",
        char_limit=200,
    )

    assert all(len(chunk.text) <= 200 for chunk in chunks)


def test_chunk_python_splits_large_class():
    content = (
        "class Example:\n"
        + "    value = 1\n" * 50
    )

    chunks = chunk_python(
        content,
        "example.py",
        char_limit=100,
    )

    assert len(chunks) > 1
    assert "".join(chunk.text for chunk in chunks) == content
    assert all(len(chunk.text) <= 100 for chunk in chunks)