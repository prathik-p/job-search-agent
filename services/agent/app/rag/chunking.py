"""Chunking strategies to compare in evals."""

from llama_index.core.node_parser import SentenceSplitter

def split_sections(text: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    heading = "Overview"
    lines: list[str] = []

    for line in text.splitlines():
        if line.startswith("## "):
            sections.append((heading, "\n".join(lines).strip()))   
            heading = line[3:].strip() 
            lines = [line]                     
        else:
            lines.append(line)

    sections.append((heading, "\n".join(lines).strip()))      
    return [(h, body) for h, body in sections if body] 


def get_splitter(name: str) -> SentenceSplitter | None:
    if name == "section":
        return None  # one chunk per section, no further splitting
    if name == "fixed":
        return SentenceSplitter(chunk_size=256, chunk_overlap=32)
    raise ValueError(f"unknown chunker: {name}")
