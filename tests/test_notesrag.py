from langchain_core.language_models import FakeListChatModel

from notesrag.cli import make_parser, cmd_ask, cmd_index
from notesrag.core import build_chain, build_chunks, load_retriever, save_index

NOTES = "notes"


def test_chunks_keep_source_and_heading():
    chunks = build_chunks(NOTES)
    assert chunks
    assert all(c.metadata["source"].endswith(".md") for c in chunks)
    chain_note = [c for c in chunks if "Chain care" in c.metadata.get("h2", "")]
    assert chain_note and chain_note[0].metadata["source"] == "bike-maintenance.md"


def test_retrieval_finds_right_note(tmp_path):
    save_index(build_chunks(NOTES), tmp_path)
    retriever = load_retriever(tmp_path, k=2)
    docs = retriever.invoke("how often do I feed the starter")
    assert docs[0].metadata["source"] == "sourdough.md"
    docs = retriever.invoke("undo the last commit")
    assert docs[0].metadata["source"] == "git-tips.md"


def test_chain_with_fake_model(tmp_path):
    save_index(build_chunks(NOTES), tmp_path)
    retriever = load_retriever(tmp_path, k=2)
    model = FakeListChatModel(responses=["Once a day [1]."])
    assert build_chain(retriever, model).invoke("how often do I feed the starter") == "Once a day [1]."


def test_cli_index_and_ask(tmp_path, capsys):
    idx = str(tmp_path / "idx")
    args = make_parser().parse_args(["--index-dir", idx, "index", NOTES])
    cmd_index(args)
    args = make_parser().parse_args(["--index-dir", idx, "ask", "change the router password", "--k", "2"])
    cmd_ask(args, model=FakeListChatModel(responses=["Change it first [1]."]))
    out = capsys.readouterr().out
    assert "Change it first [1]." in out
    assert "home-networking.md" in out and "Router setup" in out


def test_show_sources_only_needs_no_model(tmp_path, capsys):
    idx = str(tmp_path / "idx")
    cmd_index(make_parser().parse_args(["--index-dir", idx, "index", NOTES]))
    args = make_parser().parse_args(["--index-dir", idx, "ask", "dutch oven temperature", "--show-sources-only"])
    cmd_ask(args)
    out = capsys.readouterr().out
    assert "sourdough.md" in out and "240 C" in out
