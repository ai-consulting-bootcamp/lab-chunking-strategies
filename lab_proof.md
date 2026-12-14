# Lab Proof: Different Ways to Chunk a Podcast and a PDF

**Author:** Moritz Glas · Ironhack AI Consulting & Integration Bootcamp, Week 8
**Entry point for the reviewer.** All code, outputs and analyses are in the executed notebook
[`chunking_strategies.ipynb`](./chunking_strategies.ipynb). This file summarizes the workflow, one complete run, the results,
the recommendations and the limitations, and links to the supporting files.

---

## 1. Files in this submission

| File | What it is |
|---|---|
| [`chunking_strategies.ipynb`](./chunking_strategies.ipynb) | Executed notebook, Steps 1-8 (code, outputs, analysis after every step) |
| [`data/podcast_transcript.txt`](./data/podcast_transcript.txt) | Whisper transcript of the podcast (cached, so the notebook runs without a new API call) |
| [`data/ai_hleg_ethics_guidelines_en.pdf`](./data/ai_hleg_ethics_guidelines_en.pdf) | PDF source: EU AI HLEG "Ethics Guidelines for Trustworthy AI" (41 pages) |
| [`data/trustworthy_ai_framework_slides.pdf`](./data/trustworthy_ai_framework_slides.pdf) | Second PDF provided by the TA (image-only slides, see limitations) |
| [`figures/`](./figures/) | The three charts from Steps 5 and 6 as PNG files |
| `.env.example` | Template for the `OPENAI_API_KEY` (the real `.env` and the audio files are git-ignored) |

**How to run:** create `.env` from `.env.example`, put the podcast audio at `data/trustworthy_ai_podcast.m4a` (only needed if the transcript
is deleted), open the notebook and run all cells. The first cell installs all packages; Step 5 additionally installs `sentence-transformers`.

---

## 2. Workflow (code)

| Step | What was done | Notebook section |
|---|---|---|
| 1 Setup & loading | Compressed the 30.2 MB `.m4a` to a 3.8 MB mono MP3 (Whisper limit: 25 MB), transcribed it once with `whisper-1`, extracted the PDF with `pypdf` | Step 1 |
| 2 Fixed-size | `CharacterTextSplitter(separator="")`, sizes 500/1000/2000 chars × overlap 0/50/100, boundary checks | Step 2 |
| 3 Recursive | `RecursiveCharacterTextSplitter` with 5 separator lists incl. a sentence-first and a heading-aware regex list | Step 3 |
| 4 Token-based | `TokenTextSplitter(encoding_name="cl100k_base")`, 200/500/1000 tokens; recursive splitting measured in tokens | Step 4 |
| 5 Semantic (optional) | Lab template unchanged, similarity histogram, improved version with percentile threshold + 500-token cap (`all-MiniLM-L6-v2`) | Step 5 |
| 6 Visualize | Comparison table, box plot of chunk sizes, bar chart of bad boundaries, ChunkViz-style coloured boundaries | Step 6 |
| 7 Chunk quality | Mid-sentence / mid-word / mid-paragraph checks, question/answer pairs, retrieval test with real questions | Step 7 |
| 8 Recommendations | Summary table, recommendation per content type, trade-offs, final pipeline with page/section/time metadata | Step 8 |

Quality metrics used throughout (defined in Step 2, 3 and 7):
`pct_mid_sentence` (chunk does not end with `.`, `!`, `?`), `pct_mid_word` (a word is cut in half),
`headings_at_start` (PDF section headings that start a chunk, out of 19), `pct_mid_paragraph` (PDF), `pct_qa_together` (podcast),
and fact coverage of the retrieved chunks.

---

## 3. One complete run: retrieval test on the podcast (Step 7c)

**Input**
- Question: *"What is the difference between human in the loop, human on the loop and human in command?"*
- Chunks: the podcast transcript (16,403 characters, 3,467 tokens) chunked with every strategy, embedded with `all-MiniLM-L6-v2`.
- A complete answer needs 3 facts: *click approve* (in the loop), *monitors* (on the loop), *decides when the system runs* (in command).

**Evidence produced** (notebook output, Step 7c)

| Strategy | Top-1 score | Facts in top-1 | Facts in top-3 |
|---|---|---|---|
| Fixed-size (1000 chars) | 0.372 | 1/3 | 3/3 |
| Recursive default (1000 chars) | 0.402 | 1/3 | 3/3 |
| Recursive sentence (1000 chars) | 0.485 | 1/3 | 3/3 |
| Token (200 tokens) | 0.439 | 2/3 | 3/3 |
| **Recursive sentence (200 tokens)** | **0.479** | **2/3** | 2/3 |
| Semantic (p10, max 500 tokens) | 0.435 | 0/3 | 3/3 |

Top-1 chunk of the fixed-size strategy (score 0.372) starts in the middle of a word and spends most of its length on text before the answer:

> "rade-off doesn't exist. That moves us perfectly into the how. Theory is great, but engineers need requirements. [...] Human in the loop. That's the tightest control. The AI makes a suggestion, but a human has to click approve for every single action. [...] The human just trusts the machine too much or gets fatigued and"

Top-1 chunk of the recommended strategy (score 0.479) starts and ends at sentence boundaries and is focused on the answer:

> "Let's break that down. Human in the loop. That's the tightest control. The AI makes a suggestion, but a human has to click approve for every single action. [...] Okay. So then you have human on the loop. Where the human monitors and just steps in if things look weird. And human in command."

The top-1 result of semantic chunking was the 2-sentence chunk *"Is it transparent? Is there a human in the loop?"*: it repeats the words of the question but contains no answer (Step 7c-2).

**Final output**
For the podcast, recursive splitting with sentence ends as the main separator, measured in tokens (~200 tokens, overlap 50) gives the best
top-1 result with clean boundaries. Its top-1 chunk ends right before the explanation of "human in command", which is also why a RAG system
should retrieve more than one chunk (top-k). The full recommendation is in section 5.

---

## 4. Results

### Summary (representative setups, ≈ 1,000 characters / ≈ 200 tokens; from Steps 6 and 7)

| Strategy | PDF mid-sentence | PDF mid-word | PDF mid-paragraph | PDF headings at chunk start | PDF facts in top-3 | Podcast mid-sentence | Podcast Q&A together | Podcast facts in top-1 |
|---|---|---|---|---|---|---|---|---|
| Fixed-size (1000 chars) | 98 % | 68 % | 99 % | 1/19 | 6/7 | 94 % | 28/28 | 1/3 |
| Recursive default (1000 chars) | 70 % | 0 % | 75 % | 0/19 | 0/7 | 83 % | 28/28 | 1/3 |
| Recursive sentence (1000 chars) | 7 % | 0 % | 68 % | 3/19 | 0/7 | 0 % | 28/28 | 1/3 |
| Token (200 tokens) | 93 % | 6 % | 96 % | 2/19 | 0/7 | 91 % | 28/28 | 2/3 |
| Recursive sentence (200 tokens) | 7 % | 0 % | 67 % | 3/19 | 0/7 | **0 %** | **28/28** | **2/3** |
| Recursive heading (200 tokens) | 10 % | 0 % | **60 %** | **18/19** | **7/7** | - | - | - |
| Semantic (p10, max 500 tokens) | 0 % | 0 % | - | 3/19 | 0/7 | 0 % | 25/28 | 0/3 |

### Key findings
- **Fixed-size** cuts almost every chunk mid-sentence (94-98 %) and many mid-word; the default `CharacterTextSplitter` is not even fixed-size
  (with its `"\n\n"` separator the whole podcast became one 16,402-character chunk).
- **Recursive** never cuts a word, but only becomes good with the right separators: putting sentence ends before line breaks reduced
  PDF mid-sentence endings from 70 % to 7 %, and a heading regex made 18 of 19 sections start their own chunk.
- **Token-based** sizing guarantees the token limit (1,000-character chunks vary between 155 and 291 tokens in the PDF), but on its own it is as blind to sentences as fixed-size.
- **Semantic** chunking with the template's fixed threshold of 0.7 put almost every sentence into its own chunk (97 podcast chunks from
  5,000 characters), because 99 % / 95 % of neighbouring-sentence similarities are below 0.7 with this model. A percentile threshold works better,
  but sizes stay very uneven and it fails on dialogue.
- **Podcast vs. PDF:** the transcript has no structure (1 line break, 0 blank lines), so sentence ends and overlap are all it needs.
  The PDF has structure but `pypdf` returns no paragraph markers (2,001 layout line breaks, 40 page breaks), so its structure has to be
  re-created with a custom separator list.

### Figures

Chunk size distribution per strategy (Step 6a):
![Chunk size distribution](figures/chunk_size_distribution.png)

Share of chunks that end mid-sentence or cut a word (Step 6b):
![Chunk boundary quality](figures/chunk_boundary_quality.png)

Similarity of neighbouring sentences vs. the template threshold 0.7 (Step 5b):
![Semantic similarity histogram](figures/semantic_similarity_histogram.png)

The ChunkViz-style views with coloured chunk boundaries (Step 6c) are HTML outputs and can be seen in the notebook.

---

## 5. Recommendations

### For PDF Documents:
**Recommended Strategy:** Recursive character splitting with a heading-aware separator list, chunk size measured in tokens
(`RecursiveCharacterTextSplitter.from_tiktoken_encoder`)
**Reasoning:**
- The only strategy that respects the document structure (18/19 sections start a chunk) and the only one with the full answer (7/7 requirements) in its top-3 retrieval results.
- No cut words, ~10 % mid-sentence endings (vs. 98 % fixed-size), guaranteed token limit, page and section metadata per chunk.
- **~200 tokens, overlap 50 tokens** (fits the 256-token input limit of `all-MiniLM-L6-v2`; 300-500 tokens would be fine with a larger embedding model). Filter out tiny leftover chunks such as page numbers.

### For Podcast Transcripts:
**Recommended Strategy:** Recursive character splitting with sentence ends as the main separator, chunk size measured in tokens, with overlap
**Reasoning:**
- A transcript has only sentences, so a sentence-end separator gives perfect boundaries (0 % mid-sentence, 0 % mid-word).
- Keeps all 28 question/answer pairs together and gave the best top-1 retrieval result; semantic chunking did not help on dialogue.
- **~200 tokens, overlap 50 tokens (25 %)**; for dialogue the overlap matters more than the exact split rule.

### Trade-offs Summary:
| Strategy | Pros | Cons | Best For |
|----------|------|------|----------|
| Fixed-Size | Simple, fastest, uniform sizes | 94-98 % mid-sentence, up to ~70 % mid-word, ignores structure | Baselines, uniform unstructured text |
| Recursive | No cut words, clean sentence/section boundaries with the right separators | Separator list must fit the content; uneven sizes; tiny leftovers | Structured docs (heading regex) and transcripts (sentence ends) |
| Token-Based | Exact token count, guaranteed model fit | Blind to sentences (91-93 % mid-sentence); can break multi-byte characters | Hard context or embedding limits, cost control |
| Semantic | Splits at topic changes, sentence boundaries | Template threshold unusable; very uneven sizes; weak on dialogue; costly | Long formal texts, with percentile threshold and size cap |
| **Recursive + tokens** | Clean boundaries and a hard token limit | Needs tokenizer and content-specific separators | **Production RAG for both content types** |

---

## 6. Failure / limitation we hit

**Main failure: LangChain's `add_start_index=True` breaks with token-based splitters.**
While building the final pipeline with page and section metadata (Step 8), many PDF chunks ended up in the "Front matter" section.
The cause: `create_documents` subtracts `chunk_overlap` from a *character* position to find the next chunk, but with
`from_tiktoken_encoder` the overlap is given in *tokens* (50). The search starts too late and the chunk is not found.

Evidence (last cell of the notebook):
```
LangChain add_start_index=True: 88 of 231 chunks have start_index = -1
Own position lookup:            0 of 231 chunks have no position
```
**Fix:** `documents_with_positions()` looks up every chunk's position in the text itself (searching forward from the previous chunk).
Without the fix, 88 of 231 chunks (38 %) would have carried wrong page and section metadata.

**Further limitations**
- The second PDF from the TA (`Trustworthy_AI_Framework_1.pdf`, 15 pages) is a NotebookLM slide export with **0 extractable characters**; it would need OCR, so it was not used. The French version of the guidelines was skipped to keep both sources in English.
- The podcast audio (30.2 MB) exceeded the Whisper API limit of 25 MB and had to be re-encoded first.
- The lab's semantic-chunking template (fixed threshold 0.7, split only on `". "`) does not work with `all-MiniLM-L6-v2` (see section 4).
- `TokenTextSplitter` cut the multi-byte bullet `▪` in half in a few chunks, leaving a broken `�` character; it also defaults to the old `gpt2` tokenizer unless `encoding_name` is set.
- `pypdf` returns no paragraph markers, so paragraph boundaries are a heuristic (line ends with punctuation and is shorter than a full line). Different `pypdf` versions also extract slightly different text (±800 characters on this PDF), which changes some numbers by a few chunks.
- The podcast timestamps in the metadata are estimates (position in the text × duration), because the transcript was requested as plain text without timestamps.
- The retrieval test uses one question per source and a small embedding model; it shows tendencies, not a full evaluation.

---

## 7. Rubric checklist

| # | Criterion | Where |
|---|---|---|
| 1 | Multiple strategies (fixed-size, semantic, recursive) | Steps 2, 3, 5 (+ token-based in Step 4) |
| 2 | Compare audio transcript vs PDF | Every step reports both sources; analyses in Steps 2-7 |
| 3 | Effect of chunk size and overlap on retrieval quality | Step 2 grid (size × overlap), Step 7b (overlap keeps Q&A pairs), Step 7c (size vs retrieval) |
| 4 | Evaluate visually and quantitatively | Step 6 (tables, box plot, bar chart, ChunkViz view), Step 7 metrics |
| 5 | Informed recommendations | Step 8, section 5 above |
| 6, 10 | ≥ 2 strategies on both sources | 5 strategies on both sources |
| 7, 12 | Visualize size, overlap, boundaries | Steps 2c, 3d, 6a-6c, `figures/` |
| 8 | Trade-offs documented | Step 8 trade-offs table, analyses in Steps 2-7 |
| 9, 11, 13 | Recommendation per content type with reasoning | Step 8, section 5 above |
| 14 | Well-commented, organized code | Notebook: one section per step, comments on every non-trivial line |
| 15-22 | Lab Steps 1-8 | Notebook sections "Step 1" to "Step 8" |
