from pathlib import PurePosixPath
from types import MappingProxyType

def normalize_path(path: str) -> str:
    parsed = PurePosixPath(path)

    if (parsed.is_absolute() or ".." in parsed.parts or "\\" in path or ":" in path):
        raise ValueError("Invalid project-relative path")

    return parsed.as_posix()

class ProjectContext:
    def __init__(self, project_id: str, name: str, documents: list[dict]):
        self.project_id = project_id
        self.name = name

        files = {}

        for document in documents:
            path = normalize_path(document["file_path"])

            if path == ".":
                raise ValueError("Invalid file path")

            files[path] = document["content"]

        self.files = MappingProxyType(files)
        directories = {"."}

        for path in self.files:
            for parent in PurePosixPath(path).parents:
                directories.add(parent.as_posix())

    def read_text(self, file_path: str) -> str:
        path = normalize_path(file_path)

        if path not in self.files:
            raise FileNotFoundError("File not found in project")

        return self.files[path]