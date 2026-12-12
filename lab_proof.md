# Lab 8.2 Proof — Different Ways to Chunk Podcast and PDF

- **Notebook:** [chunking_strategies.ipynb](./chunking_strategies.ipynb)
- **Sources:**
  - Podcast audio: `The_Blueprint_For_Trustworthy_AI.m4a` (transcribed to `podcast_transcript.txt`)
  - PDF document: `ai_hleg_ethics_guidelines_for_trustworthy_ai-en.pdf`

---

## 1. Workflow & Implementation Summary

1. **Setup & Ingestion (Step 1):** Loaded environment variables, compressed/transcribed the >25 MB podcast audio into a cached `podcast_transcript.txt` file, and extracted text from `ai_hleg_ethics_guidelines_for_trustworthy_ai-en.pdf` via `PyPDF2`.
2. **Fixed-Size Chunking (Step 2):** Tested `CharacterTextSplitter` across `chunk_size` in `[500, 1000, 2000]` and `chunk_overlap` in `[0, 50, 100]`, inspecting boundary breaks.
3. **Recursive Character Chunking (Step 3):** Tested `RecursiveCharacterTextSplitter` across sizes `[500, 1000, 2000]` with hierarchical separators (`["\n\n", "\n", ". ", " ", ""]`) and compared against fixed-size chunking.
4. **Token-Based Chunking (Step 4):** Ran `TokenTextSplitter` (`cl100k_base`) at `500` and `1000` tokens (with `50` token overlap) and verified actual token and character lengths with `tiktoken`.
5. **Semantic Chunking & Visualizations (Steps 5–6):** Evaluated sentence-embedding similarity chunking (`all-MiniLM-L6-v2`) on a 5,000-character sample of each source and plotted chunk size distributions and strategy comparisons.
6. **Boundary Quality & Recommendations (Steps 7–8):** Measured sentence-ending preservation, paragraph boundary alignment, and mid-word cuts across strategies, then documented content-specific recommendations.

---

## 2. Representative Run: Input, Evidence & Output

### Input
- **Podcast:** `The_Blueprint_For_Trustworthy_AI.m4a` (>28 MB original audio) -> transcribed to `podcast_transcript.txt`.
- **PDF:** `ai_hleg_ethics_guidelines_for_trustworthy_ai-en.pdf`.
- **Evaluation Run:** Step 7 boundary quality check (`evaluate_chunk_quality`) across Fixed (`1000c / 100 ov`), Recursive (`1000c / 200 ov`), Token (`500t / 50 ov`), and Semantic Sample (`5k chars`).

### Evidence (Boundary Quality Results)
| Source | Strategy | Total Chunks | Mid-Sentence Break % | Sentence Preserved % | Mid-Word Cuts |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `podcast` | Fixed (1000c / 100 ov) | 19 | 100.0% | 0.0% | 9 |
| `podcast` | Recursive (1000c / 200 ov) | 21 | 100.0% | 0.0% | 0 |
| `podcast` | Token (500t / 50 ov) | 8 | 57.1% | 42.9% | 0 |
| `podcast` | Semantic Sample (5k chars) | 98 | 0.0% | 100.0% | 0 |
| `pdf` | Fixed (1000c / 100 ov) | 176 | 97.7% | 2.3% | 58 |
| `pdf` | Recursive (1000c / 200 ov) | 206 | 67.8% | 32.2% | 0 |
| `pdf` | Token (500t / 50 ov) | 73 | 95.8% | 4.2% | 0 |
| `pdf` | Semantic Sample (5k chars) | 27 | 0.0% | 100.0% | 0 |

### Final Output & Recommendations
- **PDFs:** Use **Recursive Character Chunking** (around 800–1,000 characters with ~10–20% overlap, or token-aligned sizing) to respect document structure and avoid mid-word slicing.

- **Podcast Transcripts:** Use **Token-Based Chunking** (e.g., 500 tokens with 50–75 token overlap) or sentence/punctuation-aware recursive splitting with overlap, since continuous speech lacks `\n\n` paragraph breaks.

---

## 3. Failure / Limitation Encountered

- **Whisper 25 MB Upload Limit & API Key Configuration:** The raw podcast audio exceeded 25 MB, which would fail direct Whisper upload without pre-compression/segmentation; additionally, an invalid `OPENAI_API_KEY` initially triggered a `401 AuthenticationError` until `.env` was reloaded cleanly. Downsampling audio to 16 kHz mono MP3 resolved the file-size limit while preserving transcription quality.

- **Semantic Chunking Micro-Chunks & Paragraph Metric Caveat:** Semantic chunking on the 5,000-character podcast sample produced many short segments (98 chunks total) due to frequent sentence/utterance splits, and the strict paragraph-break check (`stripped + "\n\n"`) reported 100% mid-paragraph breaks where double newlines were absent or formatted differently.