from pathlib import PurePosixPath
from types import MappingProxyType


def normalize_path(path: str) -> str:

    parsed = PurePosixPath(path)

    if (
        parsed.is_absolute()
        or ".." in parsed.parts
        or "\\" in path
        or ":" in path
    ):
        raise ValueError("Invalid project-relative path")

    return parsed.as_posix()


class ProjectContext:

    def __init__(
        self,
        project_id: str,
        name: str,
        documents: list[dict]
    ):

        self.project_id = project_id
        self.name = name

        files = {}

        # Store imported project files
        for document in documents:

            path = normalize_path(document["file_path"])

            if path == ".":
                raise ValueError("Invalid file path")

            files[path] = document["content"]

        # Create a read-only mapping of project files
        self.files = MappingProxyType(files)

        # Discover project directories
        directories = {"."}

        for path in self.files:

            for parent in PurePosixPath(path).parents:

                directories.add(parent.as_posix())

        # Store directories as a read-only instance attribute
        self.directories = frozenset(directories)

    def read_text(self, file_path: str) -> str:

        path = normalize_path(file_path)

        if path not in self.files:

            raise FileNotFoundError(
                f"File '{path}' was not found in the imported project. "
                "Use list_directory or get_project_tree to locate "
                "the correct project-relative file path."
            )

        return self.files[path]