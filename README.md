# notes-rag

Your notes are searchable by keyword but not by question; this retrieves the matching sections and has a chat model answer from them, with sources.

## Run it
```
pip install -r requirements.txt
python -m notesrag index ./notes
python -m notesrag ask "how often do I feed the starter?" --k 4
python -m notesrag ask "how do I undo a commit?" --show-sources-only   # no model needed
```

Defaults point at Ollama's OpenAI endpoint (`--base-url`, `--model`, `--api-key` change that). Retrieval is BM25 keyword matching, so a question needs words that appear in the note.
Tested with a fake chat model, not a real one. No real Ollama or other server was run here. Run the tests with `python -m pytest`.
