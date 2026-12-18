from src.tools.project_context import ProjectContext
from src.tools.directory_tools import create_directory_tools
from src.tools.file_tools import create_file_tools
from src.tools.search_tools import create_search_tools
from src.tools.project_tools import create_project_tools

def create_tools(context: ProjectContext, retriever):

    tools = [
        *create_directory_tools(context),
        *create_file_tools(context),
        *create_search_tools(context, retriever),
        *create_project_tools(context)
    ]

    return tools