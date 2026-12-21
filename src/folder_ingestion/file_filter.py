from pathlib import Path, PurePath


ALLOWED_EXTENSIONS = {
    # Python
    ".py",
    ".pyi",

    # C and C++
    ".c",
    ".cpp",
    ".cc",
    ".h",
    ".hpp",

    # Java
    ".java",

    # JavaScript and TypeScript
    ".js",
    ".jsx",
    ".ts",
    ".tsx",

    # Configuration and structured data
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".xml",

    # Shell scripts
    ".sh",
    ".bash",
    ".zsh",

    # Documentation
    ".md",
    ".markdown",
    ".txt",
    ".rst",

    # ROS and robotics
    ".srv",
    ".msg",
    ".action",
    ".launch",
    ".urdf",
    ".xacro",

    # Log files
    ".log",

    # Build configuration
    ".cmake",

    # Web development
    ".html",
    ".css",

    # Database
    ".sql",
}


ALLOWED_FILENAMES = {
    "Dockerfile",
    "Makefile",
    "CMakeLists.txt",
    "README",
    "LICENSE",
    "package.xml",
}


EXCLUDED_DIRECTORIES = {
    ".git",
    ".idea",
    ".vscode",
    ".venv",
    "venv",
    "myenv",
    "__pycache__",
    "node_modules",
    "build",
    "dist",
    ".pytest_cache",
    ".mypy_cache",
}


EXCLUDED_FILES = {
    ".env",
    "credentials.json",
    "secrets.json",
}


# Maximum file and project sizes
MAX_FILE_SIZE = 2 * 1024 * 1024           # 2 MiB
MAX_LOG_FILE_SIZE = 16 * 1024 * 1024      # 16 MiB
MAX_PROJECT_SIZE = 128 * 1024 * 1024      # 128 MiB


def get_file_size_limit(path: PurePath) -> int:
    """
    Return the maximum permitted size for a file
    based on its extension.
    """

    if path.suffix.lower() == ".log":
        return MAX_LOG_FILE_SIZE

    return MAX_FILE_SIZE


def is_allowed_file_type(path: PurePath) -> bool:
    """
    Determine whether the file type is supported.
    """

    return (
        path.suffix.lower() in ALLOWED_EXTENSIONS
        or path.name in ALLOWED_FILENAMES
    )


def is_excluded_file(path: PurePath) -> bool:
    """
    Determine whether a file should be excluded
    based on its filename.
    """

    filename = path.name.lower()

    return (
        filename in EXCLUDED_FILES
        or filename.startswith(".env.")
    )


def is_allowed_file(path: Path) -> bool:
    """
    Determine whether a file can be ingested
    and analyzed by the agent.
    """

    # Reject symbolic links
    if path.is_symlink():
        return False

    # Reject directories and non-regular files
    if not path.is_file():
        return False

    # Reject sensitive filenames
    if is_excluded_file(path):
        return False

    # Reject unsupported file types
    if not is_allowed_file_type(path):
        return False

    # Reject oversized files
    try:
        if path.stat().st_size > get_file_size_limit(path):
            return False

    except OSError:
        return False

    return True