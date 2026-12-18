from pathlib import PurePosixPath
from langchain_core.tools import tool

from src.tools.project_context import (
    ProjectContext,
    normalize_path
)

def create_directory_tools(context: ProjectContext):

    @tool
    def list_directory(directory: str = ".") -> dict:
        """List files and subdirectories in a project directory."""
        directory = normalize_path(directory)

        if directory not in context.directories:
            raise FileNotFoundError("Directory not found")

        entries = []

        for path in context.directories:
            if path == ".":
                continue

            if PurePosixPath(path).parent.as_posix() == directory:
                entries.append({
                    "path": path,
                    "type": "directory"
                })

        for path in context.files:
            if PurePosixPath(path).parent.as_posix() == directory:
                entries.append({
                    "path": path,
                    "type": "file"
                })

        entries.sort(key=lambda entry: entry["path"])

        return {
            "entries": entries[:200],
            "truncated": len(entries) > 200
        }

    @tool
    def get_project_tree() -> str:
        """Return the hierarchical directory structure of the project."""
        tree = [f"{context.name}/"]
        visited = set()

        for file_path in sorted(context.files):
            parts = PurePosixPath(file_path).parts
            for depth, part in enumerate(parts):

                if len(tree) >= 200:
                    return "\n".join(
                        tree + ["[Tree truncated]"]
                    )

                current_path = "/".join(parts[:depth + 1])

                if current_path in visited:
                    continue

                suffix = "/" if depth < len(parts) - 1 else ""

                tree.append("    " * (depth + 1) + part + suffix)

                visited.add(current_path)

        return "\n".join(tree)

    return [list_directory, get_project_tree]