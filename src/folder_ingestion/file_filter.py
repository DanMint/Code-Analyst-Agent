from pathlib import Path

ALLOWED_EXTENSIONS = {
    ".py",
    ".cpp",
    ".c",
    ".h",
    ".java",
    ".js",
    ".ts",
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml"
}

EXCLUDED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "myenv",
    "__pycache__",
    "node_modules",
    "build",
    "dist"
}

EXCLUDED_FILES = {
    ".env",
    "credentials.json",
    "secrets.json"
}

MAX_FILE_SIZE = 2 * 1024 * 1024

def is_allowed_file(path: Path) -> bool:

    if path.is_symlink() or not path.is_file():
        return False

    if path.name.lower() in EXCLUDED_FILES:
        return False

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        return False

    if path.stat().st_size > MAX_FILE_SIZE:
        return False

    return True