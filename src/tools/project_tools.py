from collections import Counter
from pathlib import PurePosixPath

from langchain_core.tools import tool

from src.tools.project_context import ProjectContext

def create_project_tools(context: ProjectContext):

    @tool
    def get_project_info() -> dict:
        """Retrieve metadata and statistics about the imported project."""
        extensions = Counter(
            PurePosixPath(path).suffix.lower()
            for path in context.files
        )

        total_lines = sum(
            len(content.splitlines())
            for content in context.files.values()
        )

        return {
            "project_id": context.project_id,
            "name": context.name,
            "file_count": len(context.files),
            "directory_count": len(context.directories) - 1,
            "total_lines": total_lines,
            "file_types": dict(extensions)
        }

    return [get_project_info]