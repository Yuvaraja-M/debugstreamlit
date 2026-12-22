from app.rag.code_scanner import scan_python_files
from app.rag.ast_parser import extract_functions
from pathlib import Path
def build_code_chunks(repo_path: str) -> list[dict]:
    """Scan a repository and return normalized function/method chunks."""
    files = scan_python_files(repo_path)
    chunks = []
    
    for file in files:
        try:
            functions = extract_functions(file["content"])
        except SyntaxError as error:
            print(f"Skipping {file['file_path']} due to SyntaxError: {error}")
            continue

        for fn in functions:
            content = fn["content"]
            if not content:
                continue

            chunk_id = (
                f"{file['file_path']}:{fn['function_name']}:"
                f"{fn['start_line']}:{fn['end_line']}"
            )
            service_name = Path(file['file_path']).stem.replace("_","-")

            chunks.append({
                "chunk_id": chunk_id,
                "content": content,
                "metadata": {
                    "file_path": file["file_path"],
                    "language": file["language"],
                    "chunk_type": fn["function_type"],
                    "function_name": fn["function_name"],
                    "class_name": fn["class_name"],
                    "start_line": fn["start_line"],
                    "end_line": fn["end_line"],
                    "service_name": service_name
                },
            })

    return chunks