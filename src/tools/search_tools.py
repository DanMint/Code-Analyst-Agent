from langchain_core.tools import tool

from src.tools.project_context import (
    ProjectContext,
    normalize_path
)

from src.retrieval.retriever import ProjectRetriever

def create_search_tools(context: ProjectContext, retriever: ProjectRetriever):

    @tool
    def keyword_search(query: str) -> dict:
        """Find exact keyword matches across imported project files."""
        if not query.strip() or len(query) > 256:
            raise ValueError("Invalid search query")

        results = []
        query = query.casefold()

        for file_path, content in context.files.items():
            for line_number, line in enumerate(content.splitlines(), start=1):
                if query in line.casefold():
                    if len(results) >= 20:
                        return {
                            "matches": results,
                            "truncated": True
                        }

                    results.append({
                        "file_path": file_path,
                        "line": line_number,
                        "content": line[:500]
                    })

        return {
            "matches": results,
            "truncated": False
        }

    @tool
    def semantic_search(query: str) -> list[dict]:
        """Find project code and documentation relevant to a natural-language query."""
        if not query.strip() or len(query) > 1000:
            raise ValueError("Invalid search query")

        documents = retriever.retrieve(query=query, project_id=context.project_id, k=10)

        results = []

        for document in documents[:5]:
            metadata = document.metadata

            if metadata.get("project_id") != context.project_id:
                continue

            try:
                path = normalize_path(metadata["file_path"])

                if path not in context.files:
                    continue

                start = metadata["start_line"]
                end = metadata["end_line"]

                if type(start) is not int or type(end) is not int:
                    continue

                lines = context.read_text(path).splitlines()

                if not 1 <= start <= end or start > len(lines):
                    continue

                end = min(end, len(lines), start + 39)

                content = "\n".join(lines[start - 1:end])

                results.append({
                    "file_path": path,
                    "start_line": start,
                    "end_line": end,
                    "content": content[:3000],
                    "content_truncated": len(content) > 3000
                })

            except (KeyError, ValueError, FileNotFoundError):
                continue

        return results

    return [keyword_search, semantic_search]