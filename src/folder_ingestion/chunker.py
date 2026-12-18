def chunk_file(
    document: dict,
    chunk_size: int = 80,
    overlap: int = 10
) -> list[dict]:

    if not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk configuration")

    lines = document["content"].splitlines()

    chunks = []
    start = 0

    while start < len(lines):

        end = min(start + chunk_size, len(lines))

        chunks.append({
            "file_path": document["file_path"],
            "content": "\n".join(lines[start:end]),
            "start_line": start + 1,
            "end_line": end
        })

        if end == len(lines):
            break

        start = end - overlap

    return chunks