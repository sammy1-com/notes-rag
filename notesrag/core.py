import json
from pathlib import Path

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

HEADERS = [("#", "h1"), ("##", "h2"), ("###", "h3")]
INDEX_DIR = ".notesrag"

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You answer questions using only the numbered notes below. "
     "Cite the notes you used like [1] or [2]. "
     "If the notes do not contain the answer, say so.\n\n{context}"),
    ("human", "{question}"),
])


def split_note(path, text):
    # Split on headings first so a chunk stays inside one section,
    # then cut long sections down to a size a prompt can hold.
    by_header = MarkdownHeaderTextSplitter(HEADERS, strip_headers=False).split_text(text)
    sizer = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)
    chunks = sizer.split_documents(by_header)
    for doc in chunks:
        doc.metadata["source"] = path
    return chunks


def build_chunks(folder):
    folder = Path(folder)
    chunks = []
    for path in sorted(folder.rglob("*.md")):
        rel = path.relative_to(folder).as_posix()
        chunks.extend(split_note(rel, path.read_text(encoding="utf-8")))
    return chunks


def save_index(chunks, index_dir):
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    data = [{"text": c.page_content, "metadata": c.metadata} for c in chunks]
    (index_dir / "index.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_retriever(index_dir, k=4):
    path = Path(index_dir) / "index.json"
    if not path.exists():
        raise FileNotFoundError(f"No index at {path}. Run: python -m notesrag index <folder>")
    data = json.loads(path.read_text(encoding="utf-8"))
    docs = [Document(page_content=d["text"], metadata=d["metadata"]) for d in data]
    if not docs:
        raise ValueError("The index is empty. Add some .md notes and index again.")
    # BM25 is cheap to build, so it is rebuilt on every load instead of stored.
    return BM25Retriever.from_documents(docs, k=k)


def heading_of(doc):
    parts = [doc.metadata[h] for _, h in HEADERS if h in doc.metadata]
    return " > ".join(parts) if parts else "(no heading)"


def format_context(docs):
    blocks = []
    for i, doc in enumerate(docs, 1):
        blocks.append(f"[{i}] {doc.metadata['source']} ({heading_of(doc)})\n{doc.page_content}")
    return "\n\n".join(blocks)


def build_chain(retriever, model):
    # question -> retrieve -> numbered context -> prompt -> model -> text
    from langchain_core.runnables import RunnablePassthrough

    return (
        {"context": retriever | format_context, "question": RunnablePassthrough()}
        | PROMPT
        | model
        | StrOutputParser()
    )


def make_model(base_url, model, api_key):
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(base_url=base_url, model=model, api_key=api_key, temperature=0)
