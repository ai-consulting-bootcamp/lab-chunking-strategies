# Lab proof: Chunking strategies for a podcast and a PDF

**Entry point for the reviewer.** Supporting files sit next to this file:
- [chunking_strategies.ipynb](chunking_strategies.ipynb): all code, outputs and written analysis (Steps 1–8)
- [data/](data/): podcast transcript, timestamped segments, slide text
- [outputs/](outputs/): statistics tables (CSV) and charts (PNG)
- Sources (provided by the TA, not included in this repo): `The_Blueprint_For_Trustworthy_AI.m4a` (15.6 min) and `Trustworthy_AI_Framework.pdf` (15 slides). To re-run the notebook, place them in `Resources/`. The shrunk audio and the cached embeddings are also left out (large, and re-created by the notebook); re-creating the embeddings calls the OpenAI API.

## 0. Goal and artifact
**Goal:** choose a chunking strategy for a RAG system that answers questions from a Trustworthy AI podcast and a Trustworthy AI PDF, by comparing fixed-size, recursive, token-based and semantic chunking on both sources.

**Artifact:** [chunking_strategies.ipynb](chunking_strategies.ipynb), created for this lab, plus the text files in `data/` and the tables and charts in `outputs/` that it produces.

## 1. Code / workflow
One Python notebook, run top to bottom ("Run All"). Paid API steps save their results to `data/` and are skipped on re-runs.

| Step | What it does | Tools |
|---|---|---|
| 1 | Shrinks the audio and transcribes it; reads the slide text from the PDF's images | OpenAI `whisper-1`, OpenAI vision model `gpt-5.6-luna`, `pypdf` |
| 2 | Fixed-size chunking: 3 sizes × 3 overlaps × 2 sources | `CharacterTextSplitter` |
| 3 | Recursive chunking, including a slides-first separator list for the PDF | `RecursiveCharacterTextSplitter` |
| 4 | Token-based chunking, and recursive chunking measured in tokens | `TokenTextSplitter`, `tiktoken` (`cl100k_base`) |
| 5 | Semantic chunking (optional step): cuts where neighbouring sentences differ most in meaning | OpenAI `text-embedding-3-small` |
| 6–7 | All methods at about 1,000 characters; every cut checked for splitting a word, sentence, text block or slide; 3 charts | `pandas`, `matplotlib` |
| 8 | Recommendations per content type | — |

## 2. One run: input, evidence, output
**Run:** recommended PDF strategy, recursive chunking with slides first, 1,000 characters, no overlap (notebook 3.3).

- **Input:** the 15 slide texts from `data/pdf_pages.json`, joined with two blank lines between slides.
- **Evidence:**
  - [outputs/step7_cut_quality.csv](outputs/step7_cut_quality.csv): 0% of its 10 cuts fall inside a slide or a text block, against 88% inside a slide for plain recursive chunking and 100% for fixed-size.
  - [outputs/chart_pdf_cut_map.png](outputs/chart_pdf_cut_map.png): every cut of this method sits on a slide border.
  - [outputs/chart_mid_sentence.png](outputs/chart_mid_sentence.png) and [outputs/chart_chunk_sizes.png](outputs/chart_chunk_sizes.png): comparison with the other methods.
- **Output:** 11 chunks of 401–973 characters, saved in [outputs/example_pdf_slide_first_1000.txt](outputs/example_pdf_slide_first_1000.txt). 7 chunks hold one slide; 4 hold two neighbouring slides (1–2, 8–9, 10–11, 12–13).

![Where each method cuts the PDF](outputs/chart_pdf_cut_map.png)

## 3. Recommendations
Full reasoning and the trade-offs table are in the notebook, Step 8.

| Content | Strategy | Size | Overlap | Key evidence |
|---|---|---|---|---|
| PDF (slides) | Recursive, slide borders first | 1,000 characters (≈200 tokens) | 0 | Only method with 0% of cuts inside a slide |
| Podcast transcript | Recursive | 1,000 characters (≈200 tokens) | 100–200 characters | 0% of cuts mid-sentence or mid-word; even chunk sizes |

**How chunk size and overlap change the chunks** (Step 2–3 tables in `outputs/`):
- Larger chunks mean fewer cuts, but each chunk mixes more content. Podcast fixed-size chunks drop from 33 (500 characters) to 9 (2,000); at 2,000 characters the whole PDF is 4 chunks of about 4 slides each.
- Overlap repeats text across a cut, so a sentence split by the cut appears whole in the next chunk (notebook 2.4). It lowers the share of chunks ending mid-sentence, from 89% to 78% for fixed-size podcast chunks at 2,000 characters with 100 characters of overlap, and from 56% to 33% for recursive PDF chunks at 1,000. The cost is duplicated text in storage and in retrieved results.
- These are effects on the chunks. Their effect on answer quality was not measured (see the limitation below).

**Limitation:** the lab measures where cuts land, not retrieval quality. A retrieval test (questions with known answers, counting how often the right chunk comes back) is the next step to confirm these choices.

## 4. Failures, limitations and workarounds

| # | Problem | Evidence | Workaround | Effect on results |
|---|---------|----------|------------|-------------------|
| 1 | The PDF has no text layer. `Trustworthy_AI_Framework.pdf` is a 15-slide NotebookLM deck: each page is one PNG image (1376×768). | `pypdf` extracted 0 characters from all 15 pages (notebook cell 1.6). | Extract each slide image and transcribe it with an OpenAI vision model (`gpt-5.6-luna`); output saved to `data/pdf_pages.json`. Rejected free OCR (Tesseract) after a manual test outside the notebook: on slide 2 it misread "AI" as "Al" and garbled body text. | The "PDF" is short slide text with no paragraphs or document sections, so it can't test the brief's assumption that PDFs have structured sections and headers. Large chunk sizes (2000 chars) may each span several slides. The vision transcription can contain errors, so it needs a manual spot check against the slides. |
| 2 | The audio file (30.2 MB, 15.6 min, .m4a) is over the OpenAI transcription upload limit (25 MB). | File size from `Resources/`. | Re-encode to mono at 32 kbps before upload (cell 1.4). | No expected loss of transcription quality for speech; not measured. |
| 3 | Brief's package list is outdated: `pypdf2` is no longer developed and continues as `pypdf`. `whisper-1` is deprecated (shutdown 26 Feb 2027). | PyPDF2 project page on PyPI: version 3.0.x is the last, and development continues as `pypdf`. OpenAI deprecations page (`whisper-1`), checked 12 Dec 2026. | Used `pypdf`; installed the text splitters as `langchain-text-splitters`, the package the notebook imports from; kept `whisper-1` because it still returns timestamped segments. | None for this lab; the notebook needs updating after Feb 2027. |
| 4 | My sentence splitter for semantic chunking (5.1) treated list numbers like "1." as sentence ends. | First run of 5.5: PDF chunk 3 read "Lawful AI Complying with all applicable laws and regulations. 2." | Changed the split rule to skip punctuation that follows a digit; re-ran the embeddings for the new sentence list. | First-run PDF semantic results are not comparable; only the re-run is reported. |
| 5 | Step 5 (optional) departs from the brief: it uses OpenAI `text-embedding-3-small` instead of the brief's local `sentence-transformers` model, and a relative threshold instead of a fixed 0.7. | Notebook 5.0 and 5.3: with this model, 99% of neighbouring-sentence pairs score below 0.7, so the fixed threshold made almost every sentence its own chunk. | OpenAI embeddings reuse the existing API key and avoid installing PyTorch (the brief suggests Colab for this step). Both thresholds are run and reported (5.4). | Semantic results are not directly comparable to a `sentence-transformers` run; the method is the same, the similarity scale differs. |

## 5. Reusable rule for the next lab
Before choosing a splitter, inspect the raw text: count its line breaks and blank lines, and check that the file has a text layer at all. In this lab the transcript had zero line breaks and the PDF had zero extractable characters, and both facts decided which methods could work.
