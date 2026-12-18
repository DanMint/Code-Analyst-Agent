import os
from pathlib import Path

from src.folder_ingestion.file_filter import (
    is_allowed_file,
    EXCLUDED_DIRECTORIES
)

def load_folder(folder_path: str) -> list[Path]:
    root = Path(folder_path).resolve(strict=True)

    if not root.is_dir():
        raise ValueError

    files = []

    for directory, subdirs, filenames in os.walk(root, followlinks=False):
        subdirs[:] = [
            name for name in subdirs
            if name not in EXCLUDED_DIRECTORIES
            and not (Path(directory) / name).is_symlink()
        ]

        for filename in filenames:

            path = Path(directory) / filename

            if is_allowed_file(path):
                files.append(path)

    return sorted(files)