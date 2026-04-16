def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    cleaned = " ".join(text.split())
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    total = len(cleaned)

    while start < total:
        end = min(start + chunk_size, total)
        chunks.append(cleaned[start:end])
        if end == total:
            break
        start = max(end - overlap, 0)

    return chunks