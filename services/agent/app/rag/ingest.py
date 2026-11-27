"""Ingestion pipeline (LlamaIndex)."""

import argparse
import hashlib
import uuid
from pathlib import Path

from llama_index.core.node_parser import SentenceSplitter
from sqlalchemy import delete, select

from app.config import get_settings
from app.db.models import ProfileChunk, ProfileDocument
from app.db.session import SessionLocal
from app.integrations.llm import get_embedder
from app.rag.chunking import get_splitter, split_sections

PROFILE_DIR = Path("/data/profile")
DEFAULT_CHUNKER = "fixed"

def find_files(root: Path) -> list[Path]:
    """Every markdown file under root, except READMEs, templates and the sample folder."""
    files = []
    for path in sorted(root.rglob("*.md")):
        relative_parts = path.relative_to(root).parts
        if path.name == "README.md" or "template" in path.name:
            continue
        if "sample" in relative_parts:
            continue
        files.append(path)
    return files

def fingerprint(text: str, chunker: str, embedding_model: str) -> str:
    """Changes whenever anything that affects the stored chunks changes."""
    return hashlib.sha256(f"{chunker}|{embedding_model}|{text}".encode()).hexdigest()


def get_title(text: str, path: Path) -> str:
    """The first '# ' heading, or the file name if there isn't one."""
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem

def chunk_document(text: str, splitter: SentenceSplitter | None) -> list[tuple[str, str]]:
    """Split a file into (heading, chunk_text) pairs. Chunks never cross a section."""
    chunks = []
    for heading, section_text in split_sections(text):
        if splitter is None:
            pieces = [section_text]
        else:
            pieces = splitter.split_text(section_text)
        for piece in pieces:
            chunks.append((heading, piece))
    return chunks

def ingest(root: Path, chunker: str) -> None:
    settings = get_settings()
    embedder = get_embedder()
    splitter = get_splitter(chunker)

    files = find_files(root)
    if not files:
        print(f"No profile files found in {root}. Nothing changed.")
        return

    seen_sources: set[str] = set()
    ingested = skipped = 0

    with SessionLocal() as db, db.begin():
        for path in files:
            source = path.relative_to(root).as_posix()
            seen_sources.add(source)
            text = path.read_text(encoding="utf-8")
            content_hash = fingerprint(text, chunker, settings.embedding_model)

            doc = db.scalar(select(ProfileDocument).where(ProfileDocument.source == source))
            if doc is not None and doc.content_hash == content_hash:
                print(f"skip    {source}")
                skipped += 1
                continue
            if doc is None:
                doc = ProfileDocument(source=source)
                db.add(doc)
            doc.title = get_title(text, path)
            doc.raw_text = text
            doc.content_hash = content_hash
            db.flush()

            chunks = chunk_document(text, splitter)
            vectors = embedder.get_text_embedding_batch([chunk_text for _, chunk_text in chunks])

            db.execute(delete(ProfileChunk).where(ProfileChunk.document_id == doc.id))
            db.add_all([
                ProfileChunk(
                    id=uuid.uuid5(uuid.NAMESPACE_URL, f"{source}|{chunker}|{i}|{chunk_text}"),
                    document_id=doc.id,
                    text=chunk_text,
                    embedding=vector,
                    metadata_={
                        "section_key": f"{source}#{heading}",
                        "heading": heading,
                        "source": source,
                        "chunker": chunker,
                    },
                )
                for i, ((heading, chunk_text), vector) in enumerate(zip(chunks, vectors))
            ])
            print(f"ingest  {source}: {len(chunks)} chunks")
            ingested += 1

        removed = db.execute(
            delete(ProfileDocument).where(ProfileDocument.source.not_in(seen_sources))
        ).rowcount

    print(f"done: {ingested} ingested, {skipped} skipped, {removed} removed")

def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest profile markdown into profile_chunks.")
    parser.add_argument("--chunker", default=DEFAULT_CHUNKER, help="fixed or section")
    parser.add_argument("--dir", type=Path, default=PROFILE_DIR, help="profile folder to ingest")
    args = parser.parse_args()
    ingest(args.dir, args.chunker)


if __name__ == "__main__":
    main()