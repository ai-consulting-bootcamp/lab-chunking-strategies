# Lab proof: Different Ways to Chunk a Podcast and a PDF

## The lab

**Goal:** compare chunking strategies for a RAG system over two sources on **Trustworthy AI**, and recommend one strategy per content type.

| Source | File | What it is |
|---|---|---|
| Podcast | `resources/The_Blueprint_For_Trustworthy_AI.m4a` | 15.6-minute conversation (30.2 MB). Transcribed with OpenAI `whisper-1` into [`data/podcast_transcript.txt`](data/podcast_transcript.txt): 16,352 characters, no line breaks, no speaker labels. |
| PDF | `resources/ai_hleg_ethics_guidelines_for_trustworthy_ai-en_….pdf` | EU High-Level Expert Group *Ethics Guidelines for Trustworthy AI*, 41 pages, 155,622 characters extracted with `pypdf`. |

The second PDF provided, `Trustworthy_AI_Framework.pdf`, is a scanned (image-only) file: `pypdf` extracts 0 characters from its 15 pages, so it can't be chunked without OCR.

**Strategies compared:** fixed-size (`CharacterTextSplitter`), recursive (`RecursiveCharacterTextSplitter`, two separator priorities, plus a normalized-PDF variant), token-based (`TokenTextSplitter`, `cl100k_base`) and semantic (OpenAI `text-embedding-3-small`, on 5,000-character samples). That makes 42 chunkings in total, all built with `langchain_text_splitters`.

## Files

- **Notebook (all code, results and analysis):** [`chunking_strategies.ipynb`](chunking_strategies.ipynb), Steps 1–8.
- **Plots (`outputs/`):**
  - [`chunk_boundaries_pdf.png`](outputs/chunk_boundaries_pdf.png) and [`chunk_boundaries_podcast.png`](outputs/chunk_boundaries_podcast.png): ChunkViz-style view of where each strategy cuts the same passage (Step 6.3)
  - [`chunk_sizes_podcast.png`](outputs/chunk_sizes_podcast.png): chunk-size distribution per strategy, podcast (Step 6.2)
  - [`chunk_sizes_pdf.png`](outputs/chunk_sizes_pdf.png): chunk-size distribution per strategy, PDF (Step 6.2)
  - [`chunk_quality.png`](outputs/chunk_quality.png): % of cuts that land mid-sentence / mid-paragraph (Step 7)
  - [`semantic_similarity.png`](outputs/semantic_similarity.png): consecutive-sentence similarity with the chosen threshold (Step 5)

Chunk-size distributions (each dot is one chunk). Fixed-size chunks are all exactly `chunk_size`; recursive and semantic chunks vary.

<p>
  <img src="outputs/chunk_sizes_podcast.png" alt="Podcast chunk-size distribution by strategy" width="49%">
  <img src="outputs/chunk_sizes_pdf.png" alt="PDF chunk-size distribution by strategy" width="49%">
</p>
- **Cached data (`data/`):** the transcript and the sentence embeddings, so re-running the notebook doesn't call the OpenAI API again.

**To re-run:** put the source files provided in `resources/` (ignored by git because they're large), and put `OPENAI_API_KEY=…` in `.env` (also ignored). The API key is only needed if the caches in `data/` are deleted.

## Example run: the recommended PDF configuration

**Input**
- Source: the HLEG PDF text after normalization (notebook 3.6, `pdf_unwrapped`). Space-only lines became paragraph breaks (`"\n\n"`), line wraps inside paragraphs were joined, each section header was attached to its section, and lone page numbers were removed.
- Splitter: `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, separators=["\n\n", "\n", ". ", " ", ""], keep_separator="end")`

**Evidence** (`final_summary_df` and `normalization_df` in the notebook)

| Metric | Normalized text (this run) | Same splitter on raw PDF text | Fixed-size 1,000 / 0 on raw text |
|---|---|---|---|
| Chunks | 231 | 201 | 156 |
| Chunk length (chars): mean / min / max | 708 / 15 / 999 | 876 / 65 / 998 | 996 / 619 / 1,000 |
| Tokens (`cl100k_base`): mean / max | 135 / 269 | 174 / 279 | 199 / 290 |
| Cuts mid-word | 0.0% | 0.0% | 66.5% |
| Cuts mid-sentence (chunk doesn't end with `.` `!` `?`) | **19.1%** | 67.0% | 98.7% |
| Cuts mid-paragraph | **57.8%** | 73.0% | 97.4% |
| Section headers that start a chunk (19 headers) | **94.7%** | 10.5% | 5.3% |

Boundary example around the section header "4. Transparency" (`⏎` = line break, `•` = a bullet glyph from the PDF):

```text
NORMALIZED: the previous chunk ends on a complete sentence, the next chunk starts with the header
  …• Did you ensure an oversight mechanism to log when, where, how, by whom and for what purpose data was accessed?
  ✂
  4. Transparency⏎Traceability: • Did you establish measures that can ensure traceability? …

RAW TEXT: the chunk containing the header starts mid-sentence, and the header sits in the middle of it
  governance? ⏎• Did you assess who can access users' data, and under what circumstances? … 4. Transparency …
```

**Seeing it:** the same passage cut three ways (notebook 6.3). Each shade is one chunk, **▌** is a cut, and **↵** is a line break. This view uses 500-character chunks with no overlap, so several cuts fit in the window. Fixed-size cuts mid-word ("have t▌he", "Lea▌rning"). Recursive on the raw text leaves the header **stranded at the end of a chunk**, cut off from its own section. On the normalized text, the header **starts** a new chunk.

![Where fixed-size and recursive chunking cut the PDF around the header "4. Transparency"](outputs/chunk_boundaries_pdf.png)

**Final output:** for the PDF, 231 chunks of ≤ 1,000 characters (≤ 269 tokens). About 4 in 5 end on a complete sentence, and 18 of the 19 section headers open their own chunk. This configuration is the PDF recommendation below.

## Recommendations (from notebook Step 8)

### For PDF documents
**Recommended strategy:** normalize the extracted text, then `RecursiveCharacterTextSplitter`, **1,000 characters, overlap 200**.
- The raw text hides its structure (see the limitation below). After normalization, mid-sentence cuts fall from 54–72% to **17–26%**, and **90–100%** of headers start a chunk.
- Fixed-size and token chunks end mid-sentence 94–100% and mid-paragraph 97–100% of the time.
- 1,000 characters matches the average paragraph (~1,000 characters). 500 characters splits 78% of paragraphs. 2,000 characters keeps more paragraphs whole (33% mid-paragraph), but has more mid-sentence cuts (26%) and chunks up to 525 tokens.
- **Costs:** some very short header/bullet chunks (minimum 15 characters), and 18 line-break hyphenations ("non- discrimination") left in the text.

### For podcast transcripts
**Recommended strategy:** `RecursiveCharacterTextSplitter`, **1,000 characters, overlap 200**.
- With no line breaks, the splitter cuts at `". "`: **0%** mid-sentence and mid-word at every size. Fixed-size chunks end mid-sentence 97–100% (overlap 0) and token chunks 71–100%.
- 1,000 characters gives 21 chunks of ~932 characters (max 223 tokens), about 20 short conversational sentences each. 2,000 characters leaves only 9 chunks for the whole episode.
- Semantic chunking wasn't reliable on conversation. The median neighbour similarity is 0.26 (vs 0.54 for the PDF), and chunks ranged from 6 to 2,266 characters.
- **Known flaw:** 2 of 20 cuts land after the abbreviation "A.I.".

Same stretch of conversation, 500-character chunks with no overlap (notebook 6.3). Fixed-size cuts "requireme▌nt", "Ex▌actly" and "OK,▌I"; every recursive cut follows a full stop.

![Where fixed-size and recursive chunking cut the podcast transcript](outputs/chunk_boundaries_podcast.png)

### Trade-offs summary
| Strategy | Pros | Cons | Best for |
|---|---|---|---|
| Fixed-Size | Simplest; perfectly predictable size | 85–100% of cuts mid-sentence, 39–71% mid-word; overlap repeats the broken text but doesn't fix the cut | Quick baselines |
| Recursive | Cuts at the largest natural boundary: ≤ 0.2% mid-word; 0% mid-sentence on the podcast, 17–26% on the normalized PDF | Only sees separators that exist in the text (raw PDF: 54–72% mid-sentence); uneven sizes; token count varies (up to 591 tokens at 2,000 chars) | Both sources here, after text cleaning for the PDF |
| Token-Based | Exact token budget (every chunk ≤ 500 / 1,000 tokens) | 71–100% mid-sentence, 97–100% mid-paragraph; one PDF chunk per size had a broken character (`�`) | Hard embedding/LLM limits, as a final size check |
| Semantic | Breaks at topic changes; 0% mid-sentence | Very uneven sizes; thresholds depend on model and text; API cost; tested only on 5,000-character samples | Topic-dense prose, combined with min/max size limits |

Boundary quality for every strategy (lower is better; notebook Step 7):

![Share of chunk cuts that land mid-sentence (podcast) and mid-sentence / mid-paragraph (PDF), by strategy](outputs/chunk_quality.png)

## Failure / limitation: the recursive splitter couldn't see the PDF's structure

**Symptom:** on the raw PDF text, `RecursiveCharacterTextSplitter` still cut **54–72%** of chunks mid-sentence (vs 0% on the podcast), and only **0–10.5%** of the 19 section headers started a chunk. The second separator priority suggested for PDFs, `["\n\n\n", "\n\n", "\n", ". "]`, produced **exactly the same chunks** as the default list.

**Cause:** `pypdf`'s output doesn't contain the structure the separators look for:
- Paragraph breaks are lines containing only spaces (`" \n \n"`), so `"\n\n"` occurs just **40** times (the page joins I added) and `"\n\n\n"` only 3 times.
- The 2,001 `"\n"` are mostly **line wraps at ~85 characters** (1,619 line wraps vs 159 paragraph breaks).

So the splitter skipped the paragraph separators and cut at `"\n"`, which usually falls in the middle of a sentence. The metric from the lab brief ("ends with `.` `!` `?` *or a newline*") hid this: under that rule the raw text scored 0% mid-sentence.

**Fix and what's still open:** normalizing the whitespace before splitting (notebook 3.6) brought mid-sentence cuts down to 17–26% and header starts up to 90–100%. Still open: line-break hyphenations, footnote markers, some tiny header/bullet chunks, and 33–78% of cuts still land mid-paragraph depending on chunk size. Splitting by section with metadata (header path, page number) would be the next step.

## Reusable rule for the next lab

**Inspect the raw text's whitespace and separators before choosing a splitter: count `"\n\n"`, `"\n"` and `". "` and look at a few cuts.** A splitter can only respect structure it can see. Measure boundaries against the original text with a metric that can't be fooled by line wraps.
