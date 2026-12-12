# Local chunk review dashboard

Optional human review companion to `chunking_strategies.ipynb`. It makes no API calls and does not rerun OCR or transcription.

## Windows PowerShell, from the repository folder

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard.py --server.address 127.0.0.1
```

Open the localhost URL printed by Streamlit. Stop with Ctrl+C.

## Inputs

The notebook's existing `outputs/pdf_ocr.txt` and `outputs/podcast_transcript.txt` are read locally. Optional `outputs/pdf_pages.json` contains a list of `{ "page": 1, "text": "..." }` records and enables page-aware splitting. Alternatively upload a UTF-8 `.txt` file. No `.env` or API credentials are used.

## Review loop

1. Select the source and a method: fixed characters (`CharacterTextSplitter` with an empty separator), recursive characters (sentence-aware separators), or tokens (`cl100k_base`).
2. Adjust size and overlap. Characters and tokens are different units; recursive overlap is a target.
3. Inspect the full chunk beside the source and the beginning of the next chunk. The source is not edited. Page-aware splitting never joins different PDF pages.
4. Record a decision, observed problems, and concrete evidence or a proposed change.
5. Change settings manually, inspect again, and record another assessment. There is no LLM interpreting notes or automatically repairing OCR.
6. Download assessments and the current chunk configuration. Save relevant downloads under `outputs/` and link them in `lab_proof.md`. Assessments are only in browser-session memory until downloaded. They retain source hashes, settings and exact chunk text; changing settings does not approve the new configuration automatically.

Counts are size statistics, not quality scores. Manual judgments do not prove retrieval performance. OCR reading-order errors remain visible. Review exported text before committing; no original PDF/audio files are required by the dashboard.
