from app.rag.chunker import build_code_chunks
from app.rag.vector_store import index_code_chunks
import sys
def main(repo_path: str = "sample_microservices"):
    chunks = build_code_chunks(repo_path)
    count = index_code_chunks(chunks)
    print(f"Indexed {count} code chunks from '{repo_path}' into ChromaDB.")
if __name__=="__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "sample_microservices"
    main(target)