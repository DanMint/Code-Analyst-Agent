from langchain_core.tools import tool

from src.tools.project_context import ProjectContext

MAX_READ_LINES = 120
MAX_READ_CHARS = 12000
MAX_LINE_CHARS = 1000

def create_file_tools(context: ProjectContext):

    @tool
    def read_file(file_path: str) -> dict:
        """Read the first page of a source file in the imported project."""

        content = context.read_text(file_path)
        lines = content.splitlines()

        selected = lines[:MAX_READ_LINES]
        result = "\n".join(selected)

        return {
            "file_path": file_path,
            "content": result[:MAX_READ_CHARS],
            "total_lines": len(lines),
            "truncated": (
                len(lines) > MAX_READ_LINES
                or len(result) > MAX_READ_CHARS
            )
        }

    @tool
    def read_file_lines(file_path: str, start_line: int, end_line: int) -> dict:
        """Read a specific range of source code lines from a project file."""
        content = context.read_text(file_path)
        lines = content.splitlines()

        if start_line < 1 or end_line < start_line:
            raise ValueError("Invalid line range")

        if start_line > len(lines):
            raise ValueError("Start line exceeds file length")

        limit = min(end_line, len(lines), start_line + MAX_READ_LINES - 1)

        selected = []
        used_chars = 0
        actual_end = start_line - 1
        clipped = False

        for number in range(start_line, limit + 1):

            line = lines[number - 1]

            if len(line) > MAX_LINE_CHARS:
                line = line[:MAX_LINE_CHARS] + " [clipped]"
                clipped = True

            if used_chars + len(line) + 1 > MAX_READ_CHARS:
                break

            selected.append(line)
            used_chars += len(line) + 1
            actual_end = number

        return {
            "file_path": file_path,
            "start_line": start_line,
            "end_line": actual_end,
            "content": "\n".join(selected),
            "truncated": clipped or actual_end < end_line
        }

    return [read_file, read_file_lines]