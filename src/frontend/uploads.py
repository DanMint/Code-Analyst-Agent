from pathlib import Path, PurePosixPath
from uuid import uuid4

from src.folder_ingestion.file_filter import (
    ALLOWED_EXTENSIONS,
    EXCLUDED_DIRECTORIES,
    EXCLUDED_FILES,
    MAX_PROJECT_SIZE,
    get_file_size_limit
)


MAX_PROJECT_FILES = 2000


def stage_uploaded_project(uploaded_files) -> Path:

    if not uploaded_files:
        raise ValueError("No files uploaded")

    documents = {}
    project_names = set()
    total_size = 0

    # Validate and filter uploaded files
    for uploaded_file in uploaded_files:

        name = uploaded_file.name
        relative_path = PurePosixPath(name)

        # Validate the relative file path
        if (
            relative_path.is_absolute()
            or ".." in relative_path.parts
            or "\\" in name
            or ":" in name
            or len(relative_path.parts) < 2
        ):
            raise ValueError("Invalid uploaded file path")

        project_names.add(relative_path.parts[0])

        # Exclude irrelevant directories
        if any(
            part in EXCLUDED_DIRECTORIES
            for part in relative_path.parts[:-1]
        ):
            continue

        # Exclude sensitive filenames
        if relative_path.name.lower() in EXCLUDED_FILES:
            continue

        # Check supported file extensions
        if relative_path.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue

        # Determine size limit based on file type
        file_size_limit = get_file_size_limit(
            relative_path
        )

        if uploaded_file.size > file_size_limit:
            continue

        # Read uploaded file content
        content = uploaded_file.getvalue()

        if len(content) > file_size_limit:
            continue

        # Enforce total project size
        if total_size + len(content) > MAX_PROJECT_SIZE:

            raise ValueError(
                f"Project exceeds size limit of "
                f"{MAX_PROJECT_SIZE / (1024 ** 2):.0f} MiB"
            )

        # Prevent duplicate file paths
        if relative_path in documents:

            raise ValueError(
                f"Duplicate file path: {relative_path}"
            )

        # Enforce accepted file count
        if len(documents) >= MAX_PROJECT_FILES:

            raise ValueError(
                f"Project exceeds {MAX_PROJECT_FILES} supported files"
            )

        documents[relative_path] = content

        total_size += len(content)

    # Validate uploaded project
    if len(project_names) != 1:
        raise ValueError("Upload one project folder at a time")

    if not documents:
        raise ValueError("No supported project files found")

    # Create application-controlled staging directory
    staging_directory = (
        Path("data/uploads") / uuid4().hex
    ).resolve()

    staging_directory.mkdir(
        parents=True,
        exist_ok=False
    )

    # Reconstruct the project directory structure
    for relative_path, content in documents.items():

        destination = staging_directory.joinpath(
            *relative_path.parts
        )

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        destination.write_bytes(content)

    project_name = next(iter(project_names))

    return staging_directory / project_name