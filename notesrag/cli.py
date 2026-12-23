import argparse
import sys

from .core import (INDEX_DIR, build_chain, build_chunks, heading_of, load_retriever,
                   make_model, save_index)


def print_sources(docs):
    for i, doc in enumerate(docs, 1):
        print(f"[{i}] {doc.metadata['source']}  ({heading_of(doc)})")


def cmd_index(args):
    chunks = build_chunks(args.folder)
    if not chunks:
        sys.exit(f"No .md files found in {args.folder}")
    save_index(chunks, args.index_dir)
    files = {c.metadata["source"] for c in chunks}
    print(f"Indexed {len(chunks)} chunks from {len(files)} notes into {args.index_dir}/index.json")


def cmd_ask(args, model=None):
    try:
        retriever = load_retriever(args.index_dir, k=args.k)
    except (FileNotFoundError, ValueError) as err:
        sys.exit(str(err))

    if args.show_sources_only:
        for i, doc in enumerate(retriever.invoke(args.question), 1):
            print(f"[{i}] {doc.metadata['source']}  ({heading_of(doc)})")
            print(doc.page_content.strip())
            print()
        return

    docs = retriever.invoke(args.question)
    model = model or make_model(args.base_url, args.model, args.api_key)
    try:
        answer = build_chain(retriever, model).invoke(args.question)
    except Exception as err:
        sys.exit(f"Could not get an answer from {args.base_url}: {err}\n"
                 "Is the server running? Use --show-sources-only to skip the model.")
    print(answer.strip())
    print("\nSources:")
    print_sources(docs)


def make_parser():
    parser = argparse.ArgumentParser(prog="notesrag", description="Ask questions about a folder of markdown notes.")
    parser.add_argument("--index-dir", default=INDEX_DIR, help="where the index lives (default %(default)s)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_index = sub.add_parser("index", help="split and index a folder of .md notes")
    p_index.add_argument("folder")
    p_index.set_defaults(func=cmd_index)

    p_ask = sub.add_parser("ask", help="ask a question about the indexed notes")
    p_ask.add_argument("question")
    p_ask.add_argument("--k", type=int, default=4, help="notes to retrieve (default %(default)s)")
    p_ask.add_argument("--show-sources-only", action="store_true", help="print retrieved chunks, no model call")
    p_ask.add_argument("--base-url", default="http://localhost:11434/v1", help="OpenAI-compatible endpoint (default Ollama)")
    p_ask.add_argument("--model", default="llama3.2", help="model name (default %(default)s)")
    p_ask.add_argument("--api-key", default="ollama", help="Ollama ignores the key but the client needs one")
    p_ask.set_defaults(func=cmd_ask)
    return parser


def main(argv=None):
    args = make_parser().parse_args(argv)
    args.func(args)
