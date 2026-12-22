
from pathlib import Path

EXCLUDED_DIRS = {
    ".git",
    "__pycache__",
    "venv",
    "debugenv",
    "node_modules",
    ".venv"
}

MAX_FILE_SIZE = 1 * 1024 * 1024  # 1 MB


def scan_python_files(repo_path: str):

    root = Path(repo_path).resolve()
    code_files = []

    for file_path in root.rglob("*.py"):

        # Ignore excluded directories
        if any(part in EXCLUDED_DIRS for part in file_path.parts):
            continue

        # Ignore symbolic links
        if file_path.is_symlink():
            continue

        # Ignore files larger than 1 MB
        if file_path.stat().st_size > MAX_FILE_SIZE:
            continue

        try:
            content = file_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            code_files.append({
                "file_path": str(file_path.relative_to(root)),
                "language": "python",
                "content": content
            })

        except OSError as error:
            print(f"Could not read {file_path}: {error}")

    return code_files
