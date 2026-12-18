from pathlib import Path

def parse_file(path: Path, root: Path) -> dict:

    content = path.read_text(encoding="utf-8")

    return {
        "file_path": path.relative_to(root).as_posix(),
        "file_type": path.suffix,
        "content": content,
        "size": path.stat().st_size
    }