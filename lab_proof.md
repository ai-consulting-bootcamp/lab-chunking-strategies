# Week 8 Lab Proof: Chunking Strategies

## Purpose

This file is the submission entry point for the Week 8 chunking lab. The notebook used for the current work is [`chunking_strategies.ipynb`](./chunking_strategies.ipynb).

## Supporting files

- [Notebook](./chunking_strategies.ipynb)
- [English Ethics Guidelines PDF](<./week8 chunking documents/ai_hleg_ethics_guidelines_for_trustworthy_ai-en_87F84A41-A6E8-F38C-BFF661481B40077B_60419.pdf>)
- [Cached podcast transcript](<./week8 chunking documents/podcast_transcript.txt>)
- [Compressed audio used for transcription](<./week8 chunking documents/The_Blueprint_For_Trustworthy_AI_compressed.m4a>)

The lab compares chunking behavior for:

- The English Ethics Guidelines PDF
- The saved podcast transcript

OCR was intentionally skipped because standard PDF text extraction produced usable text from the English PDF. The original audio was preserved, and the transcript was cached locally so later notebook runs do not repeat the API call.

## Current workflow

1. Confirm the active Python environment and locate the English PDF, compressed audio, and transcript paths.
2. Load the cached transcript when available; otherwise, load `.env/.env` and transcribe the compressed audio with `gpt-transcribe`.
3. Extract standard text from the English Ethics Guidelines PDF and load the complete podcast transcript.
4. Apply fixed-size character, recursive character, and token-based chunking to both sources.
5. Compare chunk sizes, overlaps, counts, token lengths, sentence-boundary rates, and representative beginning/middle/end samples.
6. Visualize results, document failures and limitations, and make content-specific recommendations.

## Run input

The recorded experiment uses the complete extracted PDF text and the complete cached podcast transcript, so it does not make another transcription API call. The notebook also contains a fallback path for generating the transcript only when the cache is absent.

## Evidence: corrected fixed-size experiment

All tested configurations passed both verification checks:

- `length_check=True`: every chunk was at or below its configured size.
- `overlap_check=True`: adjacent chunks shared the configured number of characters.

Selected results:

| Source | Chunk size | Overlap | Number of chunks | Maximum length |
|---|---:|---:|---:|---:|
| PDF | 500 | 0 | 317 | 500 |
| PDF | 500 | 100 | 395 | 500 |
| PDF | 1,000 | 100 | 176 | 1,000 |
| PDF | 2,000 | 100 | 84 | 2,000 |
| Podcast | 500 | 0 | 33 | 500 |
| Podcast | 500 | 100 | 41 | 500 |
| Podcast | 1,000 | 100 | 19 | 1,000 |
| Podcast | 2,000 | 100 | 9 | 2,000 |

## Failures and limitations

### Failure 1: separator prevented splitting

The first implementation used `separator="\n\n"`. The PDF and transcript did not provide suitable double-newline boundaries, so each entire source remained one chunk for every tested size and overlap. This made the experiment invalid because the configured character sizes were not being applied.

**Resolution:** changed the fixed-size splitter to `separator=""`, which produced genuine character-sized chunks.

### Failure 2: whitespace stripping changed overlap verification

The first corrected run still used `strip_whitespace=True`. Removing boundary whitespace caused some configured overlaps to fail exact character comparison.

**Resolution:** changed to `strip_whitespace=False` so the splitter preserves the original characters. All length and overlap checks then passed.

### Limitation: OCR was not used

The scanned/framework PDF was not used because OCR was outside the mandatory lab scope. The English Ethics Guidelines PDF was used instead because standard extraction returned substantial text. This means the OCR path was not evaluated.

## Fixed-size comparison analysis

### Does fixed-size chunking break sentences in the middle?

Yes. Because the splitter uses `separator=""`, it splits purely by character count. A chunk can end in the middle of a sentence, word, paragraph, or heading. Overlap reduces context loss but does not prevent these breaks.

### How does it handle paragraph boundaries?

It does not detect or preserve paragraph boundaries. If a paragraph crosses the configured character limit, it is split between chunks, and the next chunk may begin with the continuation of that paragraph.

### Which content type handles fixed-size chunking better?

The podcast transcript handles it somewhat better because it is mostly linear conversational text. The PDF is more sensitive to fixed-size splitting because it contains formal paragraphs, headings, and structured sections. Neither source is handled semantically well by fixed-size chunking, so recursive chunking should preserve natural text boundaries better.

## Step 3: Recursive chunking notes

The lab instructions call the requested sizes “tokens,” but the supplied template uses `length_function=len`, which measures characters. For a fair comparison with Step 2, this notebook deliberately uses character sizes of 500, 1,000, and 2,000. True token-based chunking would require a tokenizer-based length function and would be a separate experiment.

Step 3 tests paragraph-first and sentence-first separator priorities. In addition to chunk counts and average lengths, it calculates `sentence_boundary_rate`: the proportion of non-final chunks ending at `.`, `!`, or `?`. This provides evidence about whether recursive splitting preserves sentence boundaries better than fixed-size splitting.

### Recursive-chunking findings

The findings indicate that recursive chunking generally preserves sentence boundaries better than purely fixed-size splitting because it prioritizes paragraph, line, sentence, and word boundaries before falling back to character splitting. The measured PDF results show sentence-boundary rates of approximately 28% to 33% in the tested recursive configurations.

For the podcast, recursive splitting is better suited to the transcript's conversational structure because it can preserve transcript paragraphs, line breaks, conversational phrases, and natural sentence endings. It does not identify speakers semantically, so a long speaker turn may still be divided.

For the PDF, recursive splitting may keep section headers with nearby content when newline boundaries are preserved by extraction. It is not explicitly header-aware, so it cannot guarantee that every header remains attached to its section.

## Step 4: Token-based chunking

The notebook includes `TokenTextSplitter` with the `cl100k_base` encoding. It tests token sizes of 500, 1,000, and 2,000, with overlaps of 0, 50, and 100, for both the PDF and podcast. It records actual token counts, checks the configured token limit, and calculates the same sentence-boundary metric used in Step 3.

## Step 6: Visualization and comparison methodology

Step 6 reuses the existing splitter definitions and applies representative configurations of 500/0 and 1,000/100. Fixed-size and recursive character strategies use identical character sizes and overlaps. Token-based results use the same numeric settings as tokens and are clearly labeled separately; 500 characters is not treated as equivalent to 500 tokens.

The comparison table reports chunk count, average and maximum character lengths, average and maximum token lengths, and sentence-boundary rate for both sources and all three strategies. Three simple visualizations report chunk counts, character-length distributions, and sentence-boundary rates. The trade-off discussion will distinguish measured results from theoretical advantages. Detailed boundary-quality analysis is reserved for Step 7.

### Step 6 measured results

The comparison cell produced 16 rows: two sources, two representative configurations, and four strategy variants (`fixed_character`, `recursive_paragraph_first`, `recursive_sentence_first`, and `token`). Selected results are shown below. Character and token columns are diagnostic measurements of the same chunks; the configured size unit remains explicit.

| Source | Strategy | Configuration | Chunks | Average characters | Average tokens | Sentence-boundary rate |
|---|---|---:|---:|---:|---:|---:|
| PDF | Fixed character | 500 characters / 0 overlap | 317 | 498.8 | 104.9 | 0.025 |
| PDF | Recursive paragraph-first | 500 characters / 0 overlap | 369 | 423.1 | 88.0 | 0.283 |
| PDF | Recursive sentence-first | 500 characters / 0 overlap | 404 | 390.0 | 81.2 | 0.055 |
| PDF | Token | 500 tokens / 0 overlap | 66 | 2,395.7 | 498.0 | 0.015 |
| Podcast | Fixed character | 500 characters / 0 overlap | 33 | 499.0 | 106.7 | 0.031 |
| Podcast | Recursive character | 500 characters / 0 overlap | 35 | 470.5 | 99.5 | 0.000 |
| Podcast | Token | 500 tokens / 0 overlap | 7 | 2,352.6 | 497.7 | 0.000 |

At the 1,000/100 configuration, the PDF produced 176 fixed-character chunks, 190 paragraph-first recursive chunks, 191 sentence-first recursive chunks, and 37 token chunks. The podcast produced 19 chunks for each character-based strategy and 4 token chunks.

The notebook generated three visualizations: chunk count by strategy and source, character-length distributions, and sentence-boundary rates.

### Step 6 interpretation

The measured results show that token-based chunking creates fewer, much larger character-length chunks because 500 tokens represent substantially more than 500 characters in these sources. This is evidence about unit conversion and chunk sizing, not evidence that token-based chunking is more accurate.

Token-based chunking is useful for token-budget and context-window control. It does not by itself improve model accuracy, semantic coherence, or retrieval quality. Those outcomes require a separate evaluation.

## Step 7: Chunk-quality analysis

Step 7 used the same 500/0 and 1,000/0 representative configurations and reported sentence, word, and paragraph boundary rates. These are diagnostic heuristics, not a complete semantic-quality evaluation.

For the PDF at 500/0, the measured sentence-boundary rates were 0.025 for fixed character, 0.283 for paragraph-first recursive, 0.055 for sentence-first recursive, and 0.015 for token-based chunking. At 1,000/0, the corresponding rates were 0.032, 0.337, 0.048, and 0.031.

For the podcast, the measured rates were low or zero under this punctuation-ending heuristic. This should not be interpreted as proof that the podcast chunks have no quality; it indicates that the heuristic and extracted transcript formatting do not capture all conversational boundaries.

The word-boundary and paragraph-boundary metrics are also limited: paragraph-boundary rates were zero in the tested output, and newline extraction may not preserve the source document’s original structure. The notebook printed boundary samples for qualitative inspection so these numerical limitations remain visible.

The evidence supports a cautious conclusion: paragraph-first recursive splitting produced higher measured sentence-ending rates for the PDF in these configurations, while token splitting provided the clearest token-budget control. No definitive claim about overall semantic or model accuracy is made from these metrics alone.

### Step 7 qualitative evaluation

For each source and strategy, the notebook inspected representative chunks from the beginning, middle, and end at 500/0 and 1,000/0. The inspection recorded chunk position, character length, token length, and a text preview. The review focused on sentence endings, paragraph or transcript-turn continuity, related information, and whether each sample was understandable without its neighboring chunk.

The PDF samples showed that fixed-size chunks can break words and sentences: middle samples included word continuations such as `nd to the consequences`, and ending samples included fragments such as `t deliverable`. Paragraph-first recursive samples generally began and ended at more natural content boundaries and kept more related text together. Sentence-first recursive samples also improved some boundaries, although extracted separator punctuation sometimes appeared at the beginning of a chunk. Token-based samples respected token limits but could begin or end at arbitrary textual positions.

The podcast samples showed a similar pattern. Fixed-size and token-based samples sometimes began or ended with continuations such as `t. So` or `, this isn't`, while recursive samples more often preserved complete conversational phrases. The samples still did not provide evidence that speaker turns were understood semantically, and some transcript boundaries were affected by the formatting of the cached transcript.

Combining the observations with the quantitative results gives a cautious assessment: paragraph-first recursive chunking had the strongest measured sentence-boundary results for the PDF and generally produced the most coherent-looking representative samples. Recursive splitting appeared preferable for preserving local context in the inspected samples, but this is an observation from a small manual sample, not a definitive semantic-quality measurement. Token-based chunking was strongest for controlling token budgets, not for proving model accuracy or context quality.

### Step 7 qualitative limitations

The qualitative review used previews from beginning, middle, and end positions rather than a human evaluation of every chunk. Paragraph-boundary rates remained zero because PDF and transcript extraction may not preserve original paragraph markers. The review did not include retrieval, question-answering, or human-labeled coherence testing. Therefore, the findings identify visible boundary behavior and support trade-off discussion, but they do not establish which strategy would produce the highest downstream model or retrieval accuracy.

## Token-based vs. character-based chunking

| Aspect | Character-based | Token-based |
|---|---|---|
| Measures | Characters | Model tokens |
| Best for | Simple text-size control | LLM context-window control |
| PDF at smallest setting | About 317 fixed chunks at 500 characters | 66 chunks at 500 tokens |
| Chunk meaning | 500 characters is usually less text | 500 tokens is usually much more text |
| Sentence preservation | Fixed-size may cut sentences; recursive character splitting preserves boundaries better | Token splitting also may cut sentences |
| Token-budget control | Indirect estimate of model capacity | Directly matches model input limits |
| Efficiency | Easier and faster to understand | More accurate for API usage and token budgets |

### Interpretation

Character-based chunking is easier to control and is useful for comparing document structure. Recursive character chunking also attempts to preserve paragraphs and sentences.

Token-based chunking is more appropriate when the main concern is an LLM context window, because the model processes tokens rather than characters. However, the results show low sentence-boundary rates—approximately 1.5% to 5.6% in the displayed PDF results—because token splitting prioritizes token limits over natural language boundaries.

The measured results and qualitative samples support recursive character splitting when readable local context is the priority, and token splitting when token-budget control is the priority. These are recommendations for the tested inputs, not universal claims.

## Step 8: Chunking strategy recommendations

The recommendations below are based on the configurations tested in this lab. They are best-performing tested configurations for these inputs, not universally optimal settings.

### For PDF documents

**Recommended strategy:** Paragraph-first recursive character chunking.

**Recommended tested configuration:** 1,000 characters with 0-character overlap for boundary preservation. The 1,000/0 configuration produced the highest measured PDF sentence-boundary rate in the quality analysis: 0.337. A 1,000/100 configuration was also tested and produced 190 chunks with a sentence-boundary rate of 0.317; it is a practical alternative when repeated context is preferred.

**Reasoning:**

- The PDF contains formal sections, headings, and longer explanatory passages.
- Paragraph-first recursive splitting produced the strongest measured sentence-boundary rate among the tested PDF configurations.
- Representative samples generally kept more related material together than fixed-size and token-based samples.
- The recommendation is based on measured boundary behavior and sample inspection, not on a claim of universal semantic superiority.

### For podcast transcripts

**Recommended strategy:** Paragraph-first recursive character chunking.

**Recommended tested configuration:** 1,000 characters with 0-character overlap as a practical starting point. It reduces the number of chunks compared with 500-character settings while preserving the recursive strategy’s more coherent-looking conversational samples. The podcast punctuation heuristic returned zero sentence-boundary rates for the tested recursive configurations, so this recommendation relies partly on qualitative sample inspection and should be treated cautiously.

**Reasoning:**

- The transcript is linear and conversational, so keeping nearby phrases and transcript turns together is useful.
- Recursive samples more often appeared as complete conversational phrases than fixed-size or token-based samples.
- The 1,000-character setting produced fewer chunks than 500 characters for this transcript.
- Speaker identity and conversational meaning were not evaluated by a semantic model.

### Trade-offs summary

| Strategy | Measured advantages in this lab | Limitations | Best use |
|---|---|---|---|
| Fixed-size character | Simple, predictable limits; easy to validate | Visible mid-word and mid-sentence fragments | Uniform text where simplicity is the priority |
| Recursive character | Highest measured PDF sentence-boundary rates; more coherent representative samples | Variable chunk lengths; results depend on separator order | Structured PDFs and readable transcripts |
| Token-based | Direct token-budget and context-window control; all tested chunks passed token limits | Can split text at arbitrary positions; does not prove better model accuracy | LLM integrations with strict token budgets |
| Semantic | Could potentially group meaning-related content | Not implemented; requires additional dependencies and evaluation | Optional advanced experimentation outside the mandatory scope |

### Final recommendation and limitations

For the tested PDF and podcast inputs, paragraph-first recursive character chunking is the recommended default when readable local context is the priority. Token-based chunking should be used when the primary requirement is controlling model token budgets. A practical production design could combine recursive boundaries with a token limit, but that combined design was not implemented in this lab.

These recommendations are based on chunk statistics, boundary heuristics, and a small qualitative sample. Actual RAG retrieval performance, answer quality, and downstream model accuracy were not evaluated. Therefore, the lab does not establish which strategy would perform best in a production retrieval system.

## Completion status and limitations

Steps 1-4 and 6-8 are complete. Step 5 semantic chunking was optional and was not implemented. The notebook contains the required experiments, comparison table, visualizations, boundary analysis, representative samples, failures, limitations, and recommendations.

The recorded notebook outputs were not rerun during this cleanup. The notebook execution order was corrected so the cached transcript is used when present and the API fallback is reached only when it is absent. Actual RAG retrieval performance, answer quality, and downstream model accuracy were not evaluated.
